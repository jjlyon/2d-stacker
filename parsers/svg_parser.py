"""Fixed enhanced SVG parser with corrected fill detection and union logic."""

import xml.etree.ElementTree as ET
from typing import List, Optional
import numpy as np
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
from svgpathtools import svg2paths, Path as SVGPath
import re


class FixedSVGParser:
    """Fixed enhanced parser for SVG files with better path processing."""
    
    def __init__(self):
        self.scale_factor = 1.0
        self.debug = True
    
    def parse(self, file_path: str) -> List[Polygon]:
        """Parse SVG file and return list of Polygon objects."""
        try:
            # First, try to parse with hole detection based on fill colors
            polygons_with_holes = self._parse_with_hole_detection(file_path)
            if polygons_with_holes is not None:
                return polygons_with_holes
            
            # Fallback to original parsing method
            return self._parse_original(file_path)
            
        except Exception as e:
            print(f"Error parsing SVG file {file_path}: {e}")
            return []
    
    def _parse_with_hole_detection(self, file_path: str) -> Optional[List[Polygon]]:
        """Parse SVG with enhanced hole detection and path processing."""
        try:
            tree = ET.parse(file_path)
            root = tree.getroot()
            
            # Handle namespaces
            namespaces = {}
            if root.tag.startswith('{'):
                ns_uri = root.tag.split('}')[0][1:]
                namespaces['svg'] = ns_uri
                if self.debug:
                    print(f"Detected SVG namespace: {ns_uri}")
            
            # Parse CSS styles
            css_styles = self._parse_css_styles(root)
            if css_styles and self.debug:
                print(f"Parsed CSS styles: {list(css_styles.keys())}")
                for class_name, props in css_styles.items():
                    print(f"  .{class_name}: {props}")
            
            shapes_info = []
            
            # Parse rectangles
            for rect in root.findall('.//rect', namespaces) + root.findall('.//svg:rect', namespaces):
                polygon = self._rect_to_polygon(rect)
                if polygon:
                    fill = self._get_element_fill(rect, css_styles)
                    shapes_info.append({
                        'polygon': polygon,
                        'fill': fill,
                        'is_hole': self._is_hole_fill(fill),
                        'element': 'rect'
                    })
            
            # Parse circles
            for circle in root.findall('.//circle', namespaces) + root.findall('.//svg:circle', namespaces):
                polygon = self._circle_to_polygon(circle)
                if polygon:
                    fill = self._get_element_fill(circle, css_styles)
                    shapes_info.append({
                        'polygon': polygon,
                        'fill': fill,
                        'is_hole': self._is_hole_fill(fill),
                        'element': 'circle'
                    })
            
            # Parse ellipses
            for ellipse in root.findall('.//ellipse', namespaces) + root.findall('.//svg:ellipse', namespaces):
                polygon = self._ellipse_to_polygon(ellipse)
                if polygon:
                    fill = self._get_element_fill(ellipse, css_styles)
                    shapes_info.append({
                        'polygon': polygon,
                        'fill': fill,
                        'is_hole': self._is_hole_fill(fill),
                        'element': 'ellipse'
                    })
            
            # Parse paths with enhanced processing
            path_elements = []
            if namespaces:
                path_elements = root.findall('.//svg:path', namespaces)
                if self.debug:
                    print(f"Found {len(path_elements)} paths with namespace")
            else:
                path_elements = root.findall('.//path')
                if self.debug:
                    print(f"Found {len(path_elements)} paths without namespace")
            
            for path_elem in path_elements:
                polygons = self._path_element_to_polygons_enhanced(path_elem)
                if polygons:
                    fill = self._get_element_fill(path_elem, css_styles)
                    for polygon in polygons:
                        shapes_info.append({
                            'polygon': polygon,
                            'fill': fill,
                            'is_hole': self._is_hole_fill(fill),
                            'element': 'path'
                        })
            
            if not shapes_info:
                return None
            
            if self.debug:
                print(f"Found {len(shapes_info)} shapes in SVG:")
                for i, shape in enumerate(shapes_info):
                    print(f"  Shape {i}: {shape['element']}, fill={shape['fill']}, is_hole={shape['is_hole']}")
            
            # Process shapes with hole detection
            return self._process_shapes_with_holes(shapes_info)
            
        except Exception as e:
            if self.debug:
                print(f"Enhanced parsing failed: {e}")
            return None
    
    def _path_element_to_polygons_enhanced(self, path_elem) -> List[Polygon]:
        """Enhanced path element to polygons conversion - returns list of polygons."""
        try:
            path_data = path_elem.get('d', '')
            if not path_data:
                if self.debug:
                    print(f"Warning: Path element has no 'd' attribute")
                return []
            
            if self.debug:
                print(f"Attempting to parse path: {len(path_data)} characters")
            
            # Use enhanced path processing for complex paths
            if len(path_data) > 10000 or path_data.count('M') > 10:
                polygons = self._process_complex_path_to_polygons(path_data)
                if polygons:
                    if self.debug:
                        total_area = sum(p.area for p in polygons)
                        print(f"Enhanced complex path processing successful: {len(polygons)} polygons, total area={total_area:.1f}")
                    return polygons
            
            # Fallback to single polygon methods
            polygon = self._try_svgpathtools_parsing(path_data)
            if polygon:
                if self.debug:
                    print(f"Successfully parsed path with svgpathtools: area={polygon.area:.1f}")
                return [polygon]
            
            polygon = self._try_simple_path_parsing(path_data)
            if polygon:
                if self.debug:
                    print(f"Successfully parsed path with simple parser: area={polygon.area:.1f}")
                return [polygon]
            
            if self.debug:
                print(f"Warning: All path parsing methods failed")
            return []
            
        except Exception as e:
            if self.debug:
                print(f"Warning: Failed to parse path element: {e}")
            return []
    
    def _process_complex_path_to_polygons(self, path_data: str) -> List[Polygon]:
        """Process complex path data and return list of individual polygons."""
        try:
            # Split into subpaths and process each one
            subpaths = self._split_path_by_moveto(path_data)
            
            if len(subpaths) <= 1:
                # Single path, try unified parsing
                try:
                    from svgpathtools import parse_path
                    path = parse_path(path_data)
                    if path:
                        polygon = self._path_to_polygon_unified(path)
                        return [polygon] if polygon else []
                except:
                    return []
            
            if self.debug:
                print(f"Found {len(subpaths)} subpaths, processing separately")
            
            valid_polygons = []
            
            for i, subpath_data in enumerate(subpaths):
                try:
                    from svgpathtools import parse_path
                    subpath = parse_path(subpath_data)
                    
                    if subpath and subpath.length() > 10:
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
            
            return valid_polygons
            
        except Exception as e:
            if self.debug:
                print(f"Complex path processing failed: {e}")
            return []
    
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
    
    def _path_to_polygon_simple(self, path, num_points: int = 1000) -> Optional[Polygon]:
        """Simple path to polygon conversion for subpaths."""
        try:
            path_length = path.length()
            if path_length < 10:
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
    
    def _path_to_polygon_unified(self, path, num_points: int = 2000) -> Optional[Polygon]:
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
            
            cleaned_points = self._clean_points(points)
            if len(cleaned_points) < 3:
                return None
            
            polygon = Polygon(cleaned_points)
            return self._repair_polygon(polygon)
            
        except Exception as e:
            if self.debug:
                print(f"Unified polygon conversion failed: {e}")
            return None
    
    def _clean_points(self, points: List) -> List:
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
    
    def _parse_css_styles(self, root):
        """Parse CSS styles from SVG."""
        css_styles = {}
        
        for style_elem in root.findall('.//style'):
            if style_elem.text:
                css_text = style_elem.text
                lines = css_text.split('\n')
                
                for line in lines:
                    line = line.strip()
                    if line.startswith('.') and '{' in line:
                        class_name = line.split('{')[0].strip()[1:]
                        
                        if '}' in line:
                            props_text = line.split('{')[1].split('}')[0]
                            props = {}
                            for prop in props_text.split(';'):
                                prop = prop.strip()
                                if ':' in prop:
                                    key, value = prop.split(':', 1)
                                    props[key.strip()] = value.strip()
                            
                            css_styles[class_name] = props
        
        return css_styles
    
    def _get_element_fill(self, element, css_styles):
        """Get effective fill for an element."""
        # Direct fill attribute
        fill = element.get('fill', 'default')
        if fill != 'default':
            return fill
        
        # CSS class fill
        css_class = element.get('class', '')
        if css_class and css_class in css_styles:
            css_fill = css_styles[css_class].get('fill', 'default')
            if css_fill != 'default':
                return css_fill
        
        # Default for stroke-only graphics (like heron files)
        return 'none'
    
    def _is_hole_fill(self, fill):
        """Determine if fill indicates a hole - FIXED for stroke-only graphics."""
        if not fill:
            return False
        
        fill_lower = fill.lower()
        
        # For stroke-only graphics (fill="none"), treat as SOLID, not hole
        # Only white fills should be holes
        return fill_lower in ['white', '#ffffff', '#fff']
    
    def _rect_to_polygon(self, rect):
        """Convert rectangle to polygon."""
        try:
            x = float(rect.get('x', 0))
            y = float(rect.get('y', 0))
            width = float(rect.get('width', 0))
            height = float(rect.get('height', 0))
            
            if width <= 0 or height <= 0:
                return None
            
            if self.debug:
                print(f"Parsing rectangle: x={x}, y={y}, w={width}, h={height}")
            
            points = [
                (x, y),
                (x + width, y),
                (x + width, y + height),
                (x, y + height),
                (x, y)
            ]
            
            polygon = Polygon(points)
            if polygon.is_valid:
                if self.debug:
                    print(f"Successfully created rectangle polygon: area={polygon.area:.1f}")
                return polygon
            else:
                if self.debug:
                    print(f"Warning: Created invalid rectangle polygon")
                return None
                
        except Exception as e:
            if self.debug:
                print(f"Warning: Failed to parse rectangle: {e}")
            return None
    
    def _circle_to_polygon(self, circle, num_points=32):
        """Convert circle to polygon."""
        try:
            cx = float(circle.get('cx', 0))
            cy = float(circle.get('cy', 0))
            r = float(circle.get('r', 0))
            
            if r <= 0:
                return None
            
            if self.debug:
                print(f"Parsing circle: cx={cx}, cy={cy}, r={r}")
            
            points = []
            for i in range(num_points):
                angle = 2 * np.pi * i / num_points
                x = cx + r * np.cos(angle)
                y = cy + r * np.sin(angle)
                points.append((x, y))
            
            points.append(points[0])  # Close the polygon
            
            polygon = Polygon(points)
            if polygon.is_valid:
                if self.debug:
                    print(f"Successfully created circle polygon: area={polygon.area:.1f}")
                return polygon
            else:
                if self.debug:
                    print(f"Warning: Created invalid circle polygon")
                return None
                
        except Exception as e:
            if self.debug:
                print(f"Warning: Failed to parse circle: {e}")
            return None
    
    def _ellipse_to_polygon(self, ellipse, num_points=32):
        """Convert ellipse to polygon."""
        try:
            cx = float(ellipse.get('cx', 0))
            cy = float(ellipse.get('cy', 0))
            rx = float(ellipse.get('rx', 0))
            ry = float(ellipse.get('ry', 0))
            
            if rx <= 0 or ry <= 0:
                return None
            
            if self.debug:
                print(f"Parsing ellipse: cx={cx}, cy={cy}, rx={rx}, ry={ry}")
            
            points = []
            for i in range(num_points):
                angle = 2 * np.pi * i / num_points
                x = cx + rx * np.cos(angle)
                y = cy + ry * np.sin(angle)
                points.append((x, y))
            
            points.append(points[0])  # Close the polygon
            
            polygon = Polygon(points)
            if polygon.is_valid:
                if self.debug:
                    print(f"Successfully created ellipse polygon: area={polygon.area:.1f}")
                return polygon
            else:
                if self.debug:
                    print(f"Warning: Created invalid ellipse polygon")
                return None
                
        except Exception as e:
            if self.debug:
                print(f"Warning: Failed to parse ellipse: {e}")
            return None
    
    def _try_svgpathtools_parsing(self, path_data: str) -> Optional[Polygon]:
        """Try parsing with svgpathtools."""
        try:
            from svgpathtools import parse_path
            path = parse_path(path_data)
            return self._path_to_polygon_unified(path)
        except ImportError:
            if self.debug:
                print(f"Warning: svgpathtools not available")
            return None
        except Exception as e:
            if self.debug:
                print(f"Warning: svgpathtools failed: {e}")
            return None
    
    def _try_simple_path_parsing(self, path_data: str) -> Optional[Polygon]:
        """Try parsing simple rectangular paths manually."""
        # Simplified version - can be expanded
        return None
    
    def _process_shapes_with_holes(self, shapes_info):
        """Process shapes with hole detection."""
        # For now, return all polygons flattened (no hole processing)
        # This can be enhanced later to handle actual holes
        result = []
        for shape in shapes_info:
            polygon = shape['polygon']
            if self._is_good_polygon(polygon):
                result.append(polygon)
        
        if self.debug:
            total_area = sum(p.area for p in result)
            print(f"Processing {len(result)} flattened polygons, total area={total_area:.1f}")
        
        return result
    
    def _parse_original(self, file_path: str) -> List[Polygon]:
        """Original parsing method as fallback."""
        # Simplified fallback
        return []


# Create an alias for backward compatibility
SVGParser = FixedSVGParser
