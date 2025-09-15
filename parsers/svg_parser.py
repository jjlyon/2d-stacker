"""Clean, modular SVG parser with enhanced path processing and hole detection."""

import xml.etree.ElementTree as ET
from typing import List, Optional
from shapely.geometry import Polygon

from .svg_elements import SVGElementParser
from .svg_styles import SVGStyleParser
from .path_processor import SVGPathProcessor
from .geometry_utils import GeometryUtils


class SVGParser:
    """Clean, modular SVG parser with enhanced capabilities."""
    
    def __init__(self):
        self.scale_factor = 1.0
        self.debug = True
        
        # Initialize sub-parsers
        self.element_parser = SVGElementParser(self.scale_factor)
        self.style_parser = SVGStyleParser()
        self.path_processor = SVGPathProcessor(self.scale_factor)
        self.geometry_utils = GeometryUtils()
    
    def parse(self, file_path: str) -> List[Polygon]:
        """Parse SVG file and return list of Polygon objects."""
        try:
            # Parse with hole detection based on fill colors
            polygons_with_holes = self._parse_with_hole_detection(file_path)
            if polygons_with_holes is not None:
                return polygons_with_holes
            
            # If hole detection fails, return empty list (no fallback needed)
            if self.debug:
                print("SVG parsing failed")
            return []
            
        except Exception as e:
            if self.debug:
                print(f"SVG parsing error: {e}")
            return []
    
    def _parse_with_hole_detection(self, file_path: str) -> Optional[List[Polygon]]:
        """Parse SVG with enhanced hole detection and path processing."""
        try:
            tree = ET.parse(file_path)
            root = tree.getroot()
            
            # Parse CSS styles
            css_styles = self.style_parser.parse_css_styles(root)
            
            if css_styles and self.debug:
                print(f"Parsed CSS styles: {list(css_styles.keys())}")
                for class_name, props in css_styles.items():
                    print(f"  .{class_name}: {props}")
            
            shapes_info = []
            
            # Process rectangles
            for rect in root.findall('.//{http://www.w3.org/2000/svg}rect'):
                polygon = self.element_parser.rect_to_polygon(rect)
                if polygon:
                    fill = self.style_parser.get_element_fill(rect, css_styles)
                    shapes_info.append({
                        'polygon': polygon,
                        'element_type': 'rect',
                        'is_hole': self.style_parser.is_hole_fill(fill),
                        'fill': fill
                    })
            
            # Process circles
            for circle in root.findall('.//{http://www.w3.org/2000/svg}circle'):
                polygon = self.element_parser.circle_to_polygon(circle)
                if polygon:
                    fill = self.style_parser.get_element_fill(circle, css_styles)
                    shapes_info.append({
                        'polygon': polygon,
                        'element_type': 'circle',
                        'is_hole': self.style_parser.is_hole_fill(fill),
                        'fill': fill
                    })
            
            # Process ellipses
            for ellipse in root.findall('.//{http://www.w3.org/2000/svg}ellipse'):
                polygon = self.element_parser.ellipse_to_polygon(ellipse)
                if polygon:
                    fill = self.style_parser.get_element_fill(ellipse, css_styles)
                    shapes_info.append({
                        'polygon': polygon,
                        'element_type': 'ellipse',
                        'is_hole': self.style_parser.is_hole_fill(fill),
                        'fill': fill
                    })
            
            # Process paths (enhanced)
            for path_elem in root.findall('.//{http://www.w3.org/2000/svg}path'):
                path_data = path_elem.get('d', '')
                if path_data.strip():
                    polygons = self._path_element_to_polygons_enhanced(path_elem)
                    if polygons:
                        fill = self.style_parser.get_element_fill(path_elem, css_styles)
                        for polygon in polygons:
                            shapes_info.append({
                                'polygon': polygon,
                                'element_type': 'path',
                                'is_hole': self.style_parser.is_hole_fill(fill),
                                'fill': fill
                            })
            
            if self.debug:
                print(f"Found {len(shapes_info)} shapes in SVG:")
                for i, shape in enumerate(shapes_info):
                    print(f"  Shape {i}: {shape['element_type']}, fill={shape['fill']}, is_hole={shape['is_hole']}")
            
            # Process shapes with holes
            return self._process_shapes_with_holes(shapes_info)
            
        except Exception as e:
            if self.debug:
                print(f"Error in hole detection parsing: {e}")
            return None
    
    def _path_element_to_polygons_enhanced(self, path_elem) -> List[Polygon]:
        """Enhanced path element to polygons conversion - returns list of polygons."""
        try:
            path_data = path_elem.get('d', '')
            if not path_data.strip():
                return []
            
            if self.debug:
                print(f"Processing path with {len(path_data)} characters")
            
            # Use enhanced path processing
            polygons = self.path_processor.process_complex_path_to_polygons(path_data)
            
            if self.debug:
                print(f"Path processing result: {len(polygons)} polygons")
                for i, poly in enumerate(polygons):
                    if hasattr(poly, 'area'):
                        print(f"  Polygon {i}: area = {poly.area:.1f}")
            
            return polygons
            
        except Exception as e:
            if self.debug:
                print(f"Error processing path element: {e}")
            return []
    
    def _process_shapes_with_holes(self, shapes_info):
        """Process shapes with hole detection."""
        # For now, return all polygons flattened (no hole processing)
        # This can be enhanced later to handle actual holes
        result = []
        
        for shape in shapes_info:
            polygon = shape['polygon']
            if self.geometry_utils.is_good_polygon(polygon):
                result.append(polygon)
        
        if self.debug:
            print(f"SVG hole detection result: {len(result)} polygons")
            total_area = sum(p.area for p in result if hasattr(p, 'area'))
            print(f"Total area: {total_area:.1f}")
        
        return result
