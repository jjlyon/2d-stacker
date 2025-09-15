"""SVG path processing for complex paths and curves."""

import re
from typing import List, Optional
from shapely.geometry import Polygon
from svgpathtools import Path as SVGPath
from .geometry_utils import GeometryUtils


class SVGPathProcessor:
    """Processor for complex SVG paths including curves and multi-subpaths."""
    
    def __init__(self, scale_factor: float = 1.0):
        self.scale_factor = scale_factor
        self.geometry_utils = GeometryUtils()
    
    def process_complex_path_to_polygons(self, path_data: str) -> List[Polygon]:
        """Process complex path data and return list of individual polygons."""
        try:
            # Split path into subpaths by moveto commands
            subpaths = self._split_path_by_moveto(path_data)
            
            if len(subpaths) <= 1:
                # Single path - try unified processing
                try:
                    path = SVGPath(path_data)
                    if path:
                        polygon = self._path_to_polygon_unified(path)
                        if polygon and self.geometry_utils.is_good_polygon(polygon):
                            return [polygon]
                except:
                    pass
            
            # Multiple subpaths - process individually
            polygons = []
            for i, subpath in enumerate(subpaths):
                if len(subpath.strip()) > 10:  # Skip very short subpaths
                    try:
                        path = SVGPath(subpath)
                        if path:
                            polygon = self._path_to_polygon_simple(path)
                            if polygon and self.geometry_utils.is_good_polygon(polygon):
                                polygons.append(polygon)
                    except Exception as e:
                        continue
            
            return polygons
            
        except Exception as e:
            return []
    
    def _split_path_by_moveto(self, path_data: str) -> List[str]:
        """Split path data into subpaths based on moveto commands."""
        # Pattern to match moveto commands (M or m)
        moveto_pattern = r'[Mm]\s*[-+]?[0-9]*\.?[0-9]+(?:[eE][-+]?[0-9]+)?\s*,?\s*[-+]?[0-9]*\.?[0-9]+(?:[eE][-+]?[0-9]+)?'
        
        # Split by moveto commands but keep the moveto commands
        parts = re.split(f'({moveto_pattern})', path_data)
        
        subpaths = []
        current_subpath = ""
        
        for part in parts:
            part = part.strip()
            if not part:
                continue
                
            if re.match(moveto_pattern, part.strip()):
                # This is a moveto command
                if current_subpath.strip():
                    # Save previous subpath
                    subpaths.append(current_subpath.strip())
                # Start new subpath with this moveto
                current_subpath = part
            else:
                # This is path data, append to current subpath
                current_subpath += " " + part
        
        # Don't forget the last subpath
        if current_subpath.strip():
            subpaths.append(current_subpath.strip())
        
        # Filter out very short subpaths
        return [sp for sp in subpaths if len(sp) > 10]
    
    def _path_to_polygon_simple(self, path, num_points: int = 1000) -> Optional[Polygon]:
        """Simple path to polygon conversion for subpaths."""
        try:
            if not path:
                return None
            
            # Sample points along the path
            points = []
            for i in range(num_points):
                t = i / (num_points - 1)
                try:
                    point = path.point(t)
                    if point is not None:
                        x = float(point.real) * self.scale_factor
                        y = float(point.imag) * self.scale_factor
                        points.append((x, y))
                except:
                    continue
            
            if len(points) < 3:
                return None
            
            # Clean and create polygon
            cleaned_points = self.geometry_utils.clean_points(points)
            if len(cleaned_points) < 3:
                return None
            
            polygon = Polygon(cleaned_points)
            return self.geometry_utils.repair_polygon(polygon)
            
        except Exception as e:
            return None
    
    def _path_to_polygon_unified(self, path, num_points: int = 2000) -> Optional[Polygon]:
        """Convert path to polygon treating it as one unified shape."""
        try:
            if not path:
                return None
            
            # Sample more points for unified processing
            points = []
            for i in range(num_points):
                t = i / (num_points - 1)
                try:
                    point = path.point(t)
                    if point is not None:
                        x = float(point.real) * self.scale_factor
                        y = float(point.imag) * self.scale_factor
                        points.append((x, y))
                except:
                    continue
            
            if len(points) < 3:
                return None
            
            # Clean and create polygon
            cleaned_points = self.geometry_utils.clean_points(points)
            if len(cleaned_points) < 3:
                return None
            
            polygon = Polygon(cleaned_points)
            return self.geometry_utils.repair_polygon(polygon)
            
        except Exception as e:
            return None
    
    def try_svgpathtools_parsing(self, path_data: str) -> Optional[Polygon]:
        """Try parsing with svgpathtools."""
        try:
            path = SVGPath(path_data)
            if path:
                return self._path_to_polygon_unified(path)
        except Exception as e:
            pass
        return None
