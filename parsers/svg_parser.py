"""SVG file parser for extracting 2D polygons."""

import xml.etree.ElementTree as ET
from typing import List
import numpy as np
from shapely.geometry import Polygon
from svgpathtools import svg2paths, Path as SVGPath
import re


class SVGParser:
    """Parser for SVG files to extract polygon shapes."""
    
    def __init__(self):
        self.scale_factor = 1.0
    
    def parse(self, file_path: str) -> List[Polygon]:
        """Parse SVG file and return list of Polygon objects."""
        try:
            # First, try to parse with hole detection based on fill colors
            polygons_with_holes = self._parse_with_hole_detection(file_path)
            if polygons_with_holes is not None:  # Changed: check for None, not empty list
                return polygons_with_holes
            
            # Fallback to original parsing
            paths, attributes = svg2paths(file_path)
            polygons = []
            
            for path, attr in zip(paths, attributes):
                # Convert SVG path to polygon
                polygon = self._path_to_polygon(path)
                if polygon and polygon.is_valid:
                    polygons.append(polygon)
            
            # Also try to parse basic shapes (rect, circle, etc.)
            basic_shapes = self._parse_basic_shapes(file_path)
            polygons.extend(basic_shapes)
            
            return polygons
            
        except Exception as e:
            print(f"Error parsing SVG file {file_path}: {e}")
            return []
    
    def _path_to_polygon(self, path: SVGPath, num_points: int = 100) -> Polygon:
        """Convert SVG path to Shapely polygon."""
        if not path:
            return None
        
        # Sample points along the path
        points = []
        for i in range(num_points + 1):
            t = i / num_points
            try:
                point = path.point(t)
                points.append((point.real, point.imag))
            except:
                continue
        
        if len(points) < 3:
            return None
        
        try:
            # Close the polygon if not already closed
            if points[0] != points[-1]:
                points.append(points[0])
            
            polygon = Polygon(points)
            return polygon if polygon.is_valid else None
        except:
            return None
    
    def _parse_with_hole_detection(self, file_path: str) -> List[Polygon]:
        """Parse SVG with hole detection based on fill colors and containment."""
        try:
            tree = ET.parse(file_path)
            root = tree.getroot()
            
            # Handle namespaces
            namespaces = {'svg': 'http://www.w3.org/2000/svg'}
            if root.tag.startswith('{'):
                ns = root.tag.split('}')[0] + '}'
                namespaces['svg'] = ns[1:-1]
            
            # Extract all shapes with their fill information
            shapes_info = []
            
            # Parse rectangles
            for rect in root.findall('.//rect', namespaces) + root.findall('.//svg:rect', namespaces):
                polygon = self._rect_to_polygon(rect)
                if polygon:
                    fill = rect.get('fill', 'black').lower()
                    shapes_info.append({
                        'polygon': polygon,
                        'fill': fill,
                        'is_hole': fill in ['white', 'none', 'transparent'],
                        'element': 'rect'
                    })
            
            # Parse circles
            for circle in root.findall('.//circle', namespaces) + root.findall('.//svg:circle', namespaces):
                polygon = self._circle_to_polygon(circle)
                if polygon:
                    fill = circle.get('fill', 'black').lower()
                    shapes_info.append({
                        'polygon': polygon,
                        'fill': fill,
                        'is_hole': fill in ['white', 'none', 'transparent'],
                        'element': 'circle'
                    })
            
            # Parse ellipses
            for ellipse in root.findall('.//ellipse', namespaces) + root.findall('.//svg:ellipse', namespaces):
                polygon = self._ellipse_to_polygon(ellipse)
                if polygon:
                    fill = ellipse.get('fill', 'black').lower()
                    shapes_info.append({
                        'polygon': polygon,
                        'fill': fill,
                        'is_hole': fill in ['white', 'none', 'transparent'],
                        'element': 'ellipse'
                    })
            
            # Parse paths (NEW!)
            for path_elem in root.findall('.//path', namespaces) + root.findall('.//svg:path', namespaces):
                polygon = self._path_element_to_polygon(path_elem)
                if polygon:
                    fill = path_elem.get('fill', 'black').lower()
                    shapes_info.append({
                        'polygon': polygon,
                        'fill': fill,
                        'is_hole': fill in ['white', 'none', 'transparent'],
                        'element': 'path'
                    })
            
            # Parse polygons (NEW!)
            for poly_elem in root.findall('.//polygon', namespaces) + root.findall('.//svg:polygon', namespaces):
                polygon = self._polygon_element_to_polygon(poly_elem)
                if polygon:
                    fill = poly_elem.get('fill', 'black').lower()
                    shapes_info.append({
                        'polygon': polygon,
                        'fill': fill,
                        'is_hole': fill in ['white', 'none', 'transparent'],
                        'element': 'polygon'
                    })
            
            # Parse polylines (NEW!)
            for polyline_elem in root.findall('.//polyline', namespaces) + root.findall('.//svg:polyline', namespaces):
                polygon = self._polyline_element_to_polygon(polyline_elem)
                if polygon:
                    fill = polyline_elem.get('fill', 'black').lower()
                    shapes_info.append({
                        'polygon': polygon,
                        'fill': fill,
                        'is_hole': fill in ['white', 'none', 'transparent'],
                        'element': 'polyline'
                    })
            
            if not shapes_info:
                return None  # Changed: return None to indicate fallback needed
            
            print(f"Found {len(shapes_info)} shapes in SVG:")
            for i, info in enumerate(shapes_info):
                print(f"  Shape {i}: {info['element']}, fill={info['fill']}, is_hole={info['is_hole']}")
            
            # Separate solid shapes and potential holes
            solid_shapes = [info for info in shapes_info if not info['is_hole']]
            hole_shapes = [info for info in shapes_info if info['is_hole']]
            
            if not solid_shapes:
                # No solid shapes, return all as regular polygons
                return [info['polygon'] for info in shapes_info]
            
            if not hole_shapes:
                # No holes, return solid shapes
                return [info['polygon'] for info in solid_shapes]
            
            # Create polygons with holes
            result_polygons = []
            
            for solid_info in solid_shapes:
                solid_polygon = solid_info['polygon']
                
                # Find holes that are contained within this solid
                holes_for_this_solid = []
                for hole_info in hole_shapes:
                    hole_polygon = hole_info['polygon']
                    if solid_polygon.contains(hole_polygon):
                        holes_for_this_solid.append(list(hole_polygon.exterior.coords))
                        print(f"    Found hole in solid: {hole_info['element']} in {solid_info['element']}")
                
                # Create polygon with holes
                if holes_for_this_solid:
                    try:
                        # Try to create polygon with all holes at once
                        polygon_with_holes = Polygon(solid_polygon.exterior.coords, holes_for_this_solid)
                        if polygon_with_holes.is_valid:
                            result_polygons.append(polygon_with_holes)
                            print(f"    Created polygon with {len(holes_for_this_solid)} holes")
                        else:
                            print(f"    Warning: Invalid polygon with {len(holes_for_this_solid)} holes, trying individual holes")
                            
                            # Fallback: Try creating holes one by one
                            working_holes = []
                            for i, hole_coords in enumerate(holes_for_this_solid):
                                try:
                                    test_polygon = Polygon(solid_polygon.exterior.coords, working_holes + [hole_coords])
                                    if test_polygon.is_valid:
                                        working_holes.append(hole_coords)
                                        print(f"      Added hole {i+1}/{len(holes_for_this_solid)}")
                                    else:
                                        print(f"      Skipped invalid hole {i+1}/{len(holes_for_this_solid)}")
                                except Exception as e:
                                    print(f"      Error adding hole {i+1}: {e}")
                            
                            if working_holes:
                                try:
                                    polygon_with_holes = Polygon(solid_polygon.exterior.coords, working_holes)
                                    result_polygons.append(polygon_with_holes)
                                    print(f"    Created polygon with {len(working_holes)} valid holes (out of {len(holes_for_this_solid)} total)")
                                except Exception as e:
                                    print(f"    Error creating polygon with working holes: {e}")
                                    result_polygons.append(solid_polygon)
                            else:
                                print(f"    No valid holes found, using solid only")
                                result_polygons.append(solid_polygon)
                                
                    except Exception as e:
                        print(f"    Warning: Failed to create polygon with holes: {e}")
                        result_polygons.append(solid_polygon)
                else:
                    result_polygons.append(solid_polygon)
            
            print(f"SVG hole detection result: {len(result_polygons)} polygons")
            return result_polygons
            
        except Exception as e:
            print(f"SVG hole detection failed: {e}")
            return None  # Changed: return None to indicate fallback needed
    
    def _path_element_to_polygon(self, path_elem) -> Polygon:
        """Convert SVG path element to polygon using svgpathtools."""
        try:
            path_data = path_elem.get('d', '')
            if not path_data:
                print(f"Warning: Path element has no 'd' attribute")
                return None
            
            # Use svgpathtools to parse the path
            try:
                from svgpathtools import parse_path
                path = parse_path(path_data)
                
                # Convert to polygon using existing method
                polygon = self._path_to_polygon(path)
                if polygon:
                    print(f"Successfully parsed path: d='{path_data[:50]}...'")
                    return polygon
                else:
                    print(f"Warning: _path_to_polygon returned None for path: {path_data[:50]}...")
                    return None
                    
            except ImportError as e:
                print(f"Warning: svgpathtools not available for path parsing: {e}")
                return None
            except Exception as e:
                print(f"Warning: svgpathtools failed to parse path '{path_data[:50]}...': {e}")
                return None
            
        except Exception as e:
            print(f"Warning: Failed to parse path element: {e}")
            return None
    
    def _polygon_element_to_polygon(self, poly_elem) -> Polygon:
        """Convert SVG polygon element to Shapely polygon."""
        try:
            points_str = poly_elem.get('points', '')
            if not points_str:
                return None
            
            # Parse points string: "x1,y1 x2,y2 x3,y3" or "x1 y1 x2 y2 x3 y3"
            points = []
            
            # Handle both comma and space separated formats
            coords_str = points_str.replace(',', ' ')
            coords = coords_str.split()
            
            # Group coordinates into pairs
            for i in range(0, len(coords) - 1, 2):
                try:
                    x = float(coords[i])
                    y = float(coords[i + 1])
                    points.append((x, y))
                except (ValueError, IndexError):
                    continue
            
            if len(points) < 3:
                return None
            
            # Close the polygon if not already closed
            if points[0] != points[-1]:
                points.append(points[0])
            
            return Polygon(points)
            
        except Exception as e:
            print(f"Warning: Failed to parse polygon element: {e}")
            return None
    
    def _polyline_element_to_polygon(self, polyline_elem) -> Polygon:
        """Convert SVG polyline element to polygon (if it forms a closed shape)."""
        try:
            points_str = polyline_elem.get('points', '')
            if not points_str:
                return None
            
            # Parse points string similar to polygon
            points = []
            coords_str = points_str.replace(',', ' ')
            coords = coords_str.split()
            
            for i in range(0, len(coords) - 1, 2):
                try:
                    x = float(coords[i])
                    y = float(coords[i + 1])
                    points.append((x, y))
                except (ValueError, IndexError):
                    continue
            
            if len(points) < 3:
                return None
            
            # Always close the polyline to make it a polygon
            if points[0] != points[-1]:
                points.append(points[0])
            
            return Polygon(points)
            
        except Exception as e:
            print(f"Warning: Failed to parse polyline element: {e}")
            return None
    
    def _parse_basic_shapes(self, file_path: str) -> List[Polygon]:
        """Parse basic SVG shapes like rectangles and circles."""
        polygons = []
        
        try:
            tree = ET.parse(file_path)
            root = tree.getroot()
            
            # Handle namespaces
            namespaces = {'svg': 'http://www.w3.org/2000/svg'}
            if root.tag.startswith('{'):
                ns = root.tag.split('}')[0] + '}'
                namespaces['svg'] = ns[1:-1]
            
            # Parse rectangles
            for rect in root.findall('.//rect', namespaces) + root.findall('.//svg:rect', namespaces):
                polygon = self._rect_to_polygon(rect)
                if polygon:
                    polygons.append(polygon)
            
            # Parse circles
            for circle in root.findall('.//circle', namespaces) + root.findall('.//svg:circle', namespaces):
                polygon = self._circle_to_polygon(circle)
                if polygon:
                    polygons.append(polygon)
            
            # Parse ellipses
            for ellipse in root.findall('.//ellipse', namespaces) + root.findall('.//svg:ellipse', namespaces):
                polygon = self._ellipse_to_polygon(ellipse)
                if polygon:
                    polygons.append(polygon)
                    
        except Exception as e:
            print(f"Warning: Could not parse basic shapes from {file_path}: {e}")
        
        return polygons
    
    def _rect_to_polygon(self, rect_elem) -> Polygon:
        """Convert SVG rectangle to polygon."""
        try:
            x = float(rect_elem.get('x', 0))
            y = float(rect_elem.get('y', 0))
            width = float(rect_elem.get('width', 0))
            height = float(rect_elem.get('height', 0))
            
            print(f"Parsing rectangle: x={x}, y={y}, w={width}, h={height}")
            
            if width <= 0 or height <= 0:
                print(f"Warning: Invalid rectangle dimensions: width={width}, height={height}")
                return None
            
            points = [
                (x, y),
                (x + width, y),
                (x + width, y + height),
                (x, y + height),
                (x, y)  # Close the polygon
            ]
            
            polygon = Polygon(points)
            if polygon.is_valid:
                print(f"Successfully created rectangle polygon: area={polygon.area:.1f}")
                return polygon
            else:
                print(f"Warning: Created invalid rectangle polygon")
                return None
            
        except Exception as e:
            print(f"Warning: Failed to parse rectangle: {e}")
            return None
    
    def _circle_to_polygon(self, circle_elem, num_points: int = 32) -> Polygon:
        """Convert SVG circle to polygon."""
        try:
            cx = float(circle_elem.get('cx', 0))
            cy = float(circle_elem.get('cy', 0))
            r = float(circle_elem.get('r', 0))
            
            print(f"Parsing circle: cx={cx}, cy={cy}, r={r}")
            
            if r <= 0:
                print(f"Warning: Invalid circle radius: {r}")
                return None
            
            points = []
            for i in range(num_points):
                angle = 2 * np.pi * i / num_points
                x = cx + r * np.cos(angle)
                y = cy + r * np.sin(angle)
                points.append((x, y))
            
            points.append(points[0])  # Close the polygon
            polygon = Polygon(points)
            
            if polygon.is_valid:
                print(f"Successfully created circle polygon: area={polygon.area:.1f}")
                return polygon
            else:
                print(f"Warning: Created invalid circle polygon")
                return None
                
        except Exception as e:
            print(f"Warning: Failed to parse circle: {e}")
            return None
    
    def _ellipse_to_polygon(self, ellipse_elem, num_points: int = 32) -> Polygon:
        """Convert SVG ellipse to polygon."""
        try:
            cx = float(ellipse_elem.get('cx', 0))
            cy = float(ellipse_elem.get('cy', 0))
            rx = float(ellipse_elem.get('rx', 0))
            ry = float(ellipse_elem.get('ry', 0))
            
            if rx <= 0 or ry <= 0:
                return None
            
            points = []
            for i in range(num_points):
                angle = 2 * np.pi * i / num_points
                x = cx + rx * np.cos(angle)
                y = cy + ry * np.sin(angle)
                points.append((x, y))
            
            points.append(points[0])  # Close the polygon
            return Polygon(points)
        except:
            return None
