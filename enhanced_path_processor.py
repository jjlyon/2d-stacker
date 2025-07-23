#!/usr/bin/env python3
"""
Enhanced path processing system for complex SVG paths.
Handles multiple subpaths and provides better diagnostics.
"""

import sys
import os
from pathlib import Path
from typing import List, Optional, Tuple
import xml.etree.ElementTree as ET

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

try:
    from shapely.geometry import Polygon, MultiPolygon
    from shapely.ops import unary_union
    import numpy as np
except ImportError:
    print("Required dependencies not available. Run in Docker environment.")
    sys.exit(1)

class EnhancedPathProcessor:
    """Enhanced processor for complex SVG paths with multiple subpaths."""
    
    def __init__(self):
        self.debug = True
        
    def process_complex_path(self, path_data: str) -> Optional[Polygon]:
        """Process complex path data with multiple subpaths."""
        
        if self.debug:
            print(f"Processing complex path: {len(path_data)} characters")
            
        try:
            # Method 1: Try to parse as single unified shape
            unified_polygon = self._try_unified_parsing(path_data)
            if unified_polygon and self._is_good_polygon(unified_polygon):
                if self.debug:
                    print(f"✅ Unified parsing successful: area={unified_polygon.area:.1f}")
                return unified_polygon
            
            # Method 2: Parse subpaths separately and union them
            subpath_polygon = self._try_subpath_parsing(path_data)
            if subpath_polygon and self._is_good_polygon(subpath_polygon):
                if self.debug:
                    print(f"✅ Subpath parsing successful: area={subpath_polygon.area:.1f}")
                return subpath_polygon
            
            # Method 3: Component filtering and repair
            filtered_polygon = self._try_component_filtering(path_data)
            if filtered_polygon and self._is_good_polygon(filtered_polygon):
                if self.debug:
                    print(f"✅ Component filtering successful: area={filtered_polygon.area:.1f}")
                return filtered_polygon
            
            if self.debug:
                print("❌ All complex path processing methods failed")
            return None
            
        except Exception as e:
            if self.debug:
                print(f"❌ Complex path processing error: {e}")
            return None
    
    def _try_unified_parsing(self, path_data: str) -> Optional[Polygon]:
        """Try to parse the entire path as a single unified shape."""
        try:
            from svgpathtools import parse_path
            
            path = parse_path(path_data)
            if not path:
                return None
            
            # Sample the entire path as one continuous shape
            polygon = self._path_to_unified_polygon(path)
            return polygon
            
        except Exception as e:
            if self.debug:
                print(f"Unified parsing failed: {e}")
            return None
    
    def _try_subpath_parsing(self, path_data: str) -> Optional[Polygon]:
        """Parse subpaths separately and union them intelligently."""
        try:
            # Split path data by moveto commands to get subpaths
            subpaths = self._split_path_by_moveto(path_data)
            
            if len(subpaths) <= 1:
                return None  # No multiple subpaths to process
            
            if self.debug:
                print(f"Found {len(subpaths)} subpaths")
            
            valid_polygons = []
            
            for i, subpath_data in enumerate(subpaths):
                try:
                    from svgpathtools import parse_path
                    subpath = parse_path(subpath_data)
                    
                    if subpath and subpath.length() > 10:  # Minimum length threshold
                        polygon = self._path_to_polygon_simple(subpath)
                        if polygon and self._is_good_polygon(polygon):
                            valid_polygons.append(polygon)
                            if self.debug:
                                print(f"  Subpath {i}: area={polygon.area:.1f} ✅")
                        else:
                            if self.debug:
                                print(f"  Subpath {i}: invalid ❌")
                    else:
                        if self.debug:
                            print(f"  Subpath {i}: too short ⚠️")
                            
                except Exception as e:
                    if self.debug:
                        print(f"  Subpath {i}: error - {e} ❌")
                    continue
            
            if not valid_polygons:
                return None
            
            if len(valid_polygons) == 1:
                return valid_polygons[0]
            
            # Union multiple valid polygons
            try:
                result = unary_union(valid_polygons)
                if isinstance(result, Polygon):
                    return result
                elif isinstance(result, MultiPolygon):
                    # Return the largest component
                    largest = max(result.geoms, key=lambda p: p.area)
                    if self.debug:
                        print(f"Returning largest component: area={largest.area:.1f}")
                    return largest
                else:
                    return None
                    
            except Exception as e:
                if self.debug:
                    print(f"Union failed: {e}")
                # Return the largest individual polygon
                return max(valid_polygons, key=lambda p: p.area)
                
        except Exception as e:
            if self.debug:
                print(f"Subpath parsing failed: {e}")
            return None
    
    def _try_component_filtering(self, path_data: str) -> Optional[Polygon]:
        """Filter and repair components from existing parsing."""
        try:
            from svgpathtools import parse_path
            
            path = parse_path(path_data)
            if not path:
                return None
            
            # Use existing path-to-polygon conversion
            polygon = self._path_to_polygon_with_repair(path)
            
            if isinstance(polygon, MultiPolygon):
                # Filter components by size and validity
                valid_components = []
                total_area = sum(p.area for p in polygon.geoms if hasattr(p, 'area'))
                
                for i, component in enumerate(polygon.geoms):
                    if (hasattr(component, 'area') and hasattr(component, 'is_valid') and
                        component.is_valid and component.area > total_area * 0.01):  # At least 1% of total
                        valid_components.append(component)
                        if self.debug:
                            print(f"  Component {i}: area={component.area:.1f} (kept)")
                    else:
                        if self.debug:
                            area = component.area if hasattr(component, 'area') else 0
                            print(f"  Component {i}: area={area:.1f} (filtered out)")
                
                if valid_components:
                    if len(valid_components) == 1:
                        return valid_components[0]
                    else:
                        # Try to union the valid components
                        try:
                            result = unary_union(valid_components)
                            if isinstance(result, Polygon):
                                return result
                            elif isinstance(result, MultiPolygon):
                                return max(result.geoms, key=lambda p: p.area)
                        except:
                            # Return the largest component
                            return max(valid_components, key=lambda p: p.area)
            
            return polygon if self._is_good_polygon(polygon) else None
            
        except Exception as e:
            if self.debug:
                print(f"Component filtering failed: {e}")
            return None
    
    def _split_path_by_moveto(self, path_data: str) -> List[str]:
        """Split path data into subpaths based on moveto commands."""
        import re
        
        # Find all moveto commands (M or m)
        moveto_pattern = r'[Mm]\s*[-+]?[0-9]*\.?[0-9]+(?:[eE][-+]?[0-9]+)?\s*,?\s*[-+]?[0-9]*\.?[0-9]+(?:[eE][-+]?[0-9]+)?'
        
        # Split by moveto commands but keep the moveto in each part
        parts = re.split(f'({moveto_pattern})', path_data)
        
        subpaths = []
        current_subpath = ""
        
        for part in parts:
            if re.match(moveto_pattern, part.strip()):
                # This is a moveto command
                if current_subpath.strip():
                    subpaths.append(current_subpath.strip())
                current_subpath = part
            else:
                # This is path data following a moveto
                current_subpath += part
        
        # Add the last subpath
        if current_subpath.strip():
            subpaths.append(current_subpath.strip())
        
        # Filter out very short subpaths
        return [sp for sp in subpaths if len(sp) > 10]
    
    def _path_to_unified_polygon(self, path, num_points: int = 2000) -> Optional[Polygon]:
        """Convert path to polygon treating it as one unified shape."""
        try:
            path_length = path.length()
            if path_length == 0:
                return None
            
            # Adaptive sampling based on complexity
            if path_length > 10000:
                num_points = 3000
            elif path_length > 5000:
                num_points = 2000
            else:
                num_points = max(1000, int(path_length / 5))
            
            points = []
            for i in range(num_points + 1):
                t = i / num_points
                try:
                    point = path.point(t)
                    x, y = point.real, point.imag
                    if abs(x) < 1e10 and abs(y) < 1e10:
                        points.append((x, y))
                except:
                    continue
            
            if len(points) < 3:
                return None
            
            # Remove duplicates and create polygon
            cleaned_points = self._clean_points(points)
            if len(cleaned_points) < 3:
                return None
            
            polygon = Polygon(cleaned_points)
            return self._repair_polygon(polygon)
            
        except Exception as e:
            if self.debug:
                print(f"Unified polygon conversion failed: {e}")
            return None
    
    def _path_to_polygon_simple(self, path, num_points: int = 1000) -> Optional[Polygon]:
        """Simple path to polygon conversion for subpaths."""
        try:
            path_length = path.length()
            if path_length < 10:  # Too short
                return None
            
            # Fewer points for subpaths to avoid over-sampling
            num_points = min(1000, max(100, int(path_length / 10)))
            
            points = []
            for i in range(num_points + 1):
                t = i / num_points
                try:
                    point = path.point(t)
                    x, y = point.real, point.imag
                    if abs(x) < 1e10 and abs(y) < 1e10:
                        points.append((x, y))
                except:
                    continue
            
            if len(points) < 3:
                return None
            
            cleaned_points = self._clean_points(points)
            if len(cleaned_points) < 3:
                return None
            
            polygon = Polygon(cleaned_points)
            return self._repair_polygon(polygon)
            
        except Exception as e:
            return None
    
    def _path_to_polygon_with_repair(self, path, num_points: int = 2000) -> Optional[Polygon]:
        """Convert path to polygon with enhanced repair capabilities."""
        # This would use the existing _path_to_polygon method from svg_parser
        # For now, use simplified version
        return self._path_to_unified_polygon(path, num_points)
    
    def _clean_points(self, points: List[Tuple[float, float]]) -> List[Tuple[float, float]]:
        """Clean and deduplicate points."""
        if not points:
            return []
        
        cleaned = [points[0]]
        tolerance = 1e-6
        
        for point in points[1:]:
            if (abs(point[0] - cleaned[-1][0]) > tolerance or 
                abs(point[1] - cleaned[-1][1]) > tolerance):
                cleaned.append(point)
        
        # Ensure polygon is closed
        if len(cleaned) > 2:
            if (abs(cleaned[0][0] - cleaned[-1][0]) > tolerance or 
                abs(cleaned[0][1] - cleaned[-1][1]) > tolerance):
                cleaned.append(cleaned[0])
        
        return cleaned
    
    def _repair_polygon(self, polygon: Polygon) -> Optional[Polygon]:
        """Repair invalid polygon."""
        if polygon.is_valid:
            return polygon
        
        try:
            # Try buffer repair
            repaired = polygon.buffer(0)
            if repaired.is_valid and repaired.area > 1e-6:
                return repaired
            
            # Try simplification
            simplified = polygon.simplify(0.1, preserve_topology=True)
            if simplified.is_valid and simplified.area > 1e-6:
                return simplified
            
            return None
            
        except:
            return None
    
    def _is_good_polygon(self, polygon) -> bool:
        """Check if polygon is good for use."""
        if not polygon:
            return False
        
        try:
            return (hasattr(polygon, 'is_valid') and polygon.is_valid and
                    hasattr(polygon, 'area') and polygon.area > 1e-6)
        except:
            return False

def test_enhanced_processing():
    """Test the enhanced processing on heron files."""
    
    print("🧪 Testing Enhanced Path Processing")
    print("=" * 40)
    
    processor = EnhancedPathProcessor()
    
    # Test files
    test_files = [
        "heron/heron_2.svg",
        "heron/heron_4.svg"  # These have MultiPolygon issues
    ]
    
    for file_path in test_files:
        if not os.path.exists(file_path):
            continue
            
        print(f"\n📄 Testing {file_path}:")
        
        try:
            tree = ET.parse(file_path)
            root = tree.getroot()
            
            # Find the path element
            paths = root.findall('.//{http://www.w3.org/2000/svg}path')
            if not paths:
                print("   No paths found")
                continue
            
            path_elem = paths[0]
            path_data = path_elem.get('d', '')
            
            if not path_data:
                print("   No path data")
                continue
            
            # Test enhanced processing
            result = processor.process_complex_path(path_data)
            
            if result:
                print(f"   ✅ Enhanced processing successful!")
                print(f"      Area: {result.area:.1f}")
                print(f"      Valid: {result.is_valid}")
                print(f"      Type: {type(result).__name__}")
            else:
                print(f"   ❌ Enhanced processing failed")
                
        except Exception as e:
            print(f"   ❌ Error: {e}")

if __name__ == "__main__":
    test_enhanced_processing()
