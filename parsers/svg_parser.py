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
    
    def _path_to_polygon(self, path: SVGPath, num_points: int = 1000) -> Polygon:
        """Convert SVG path to Shapely polygon with improved handling."""
        if not path:
            return None
        
        try:
            # Get path length to determine appropriate sampling
            path_length = path.length()
            if path_length == 0:
                return None
            
            # Adjust number of points based on path complexity and length
            if path_length > 5000:
                num_points = min(2000, int(path_length / 3))  # High detail for very complex paths
            elif path_length > 1000:
                num_points = min(1500, int(path_length / 4))  # More points for complex paths
            elif path_length > 500:
                num_points = min(1000, int(path_length / 5))  # Medium detail
            elif path_length < 100:
                num_points = max(100, int(path_length * 3))   # Minimum detail for simple paths
            
            print(f"Sampling path with {num_points} points (length: {path_length:.1f})")
            
        except:
            # Fallback if length calculation fails
            num_points = 1000
        
        # Sample points along the path
        points = []
        successful_samples = 0
        
        for i in range(num_points + 1):
            t = i / num_points
            try:
                point = path.point(t)
                x, y = point.real, point.imag
                
                # Check for valid coordinates
                if not (abs(x) > 1e10 or abs(y) > 1e10):  # Avoid extreme coordinates
                    points.append((x, y))
                    successful_samples += 1
            except Exception as e:
                # Skip problematic points
                continue
        
        print(f"Successfully sampled {successful_samples}/{num_points + 1} points")
        
        if len(points) < 3:
            print(f"Warning: Not enough valid points ({len(points)}) to create polygon")
            return None
        
        try:
            # Remove duplicate consecutive points with tighter tolerance
            cleaned_points = [points[0]]
            for point in points[1:]:
                if abs(point[0] - cleaned_points[-1][0]) > 1e-8 or abs(point[1] - cleaned_points[-1][1]) > 1e-8:
                    cleaned_points.append(point)
            
            # Close the polygon if not already closed
            if len(cleaned_points) > 2:
                if (abs(cleaned_points[0][0] - cleaned_points[-1][0]) > 1e-8 or 
                    abs(cleaned_points[0][1] - cleaned_points[-1][1]) > 1e-8):
                    cleaned_points.append(cleaned_points[0])
            
            if len(cleaned_points) < 4:  # Need at least 3 unique points + closing point
                print(f"Warning: Not enough unique points after cleaning")
                return None
            
            polygon = Polygon(cleaned_points)
            
            # Check if polygon is valid
            if not polygon.is_valid:
                print(f"Warning: Invalid polygon detected, attempting to fix...")
                try:
                    # Try to fix invalid polygon with higher precision
                    fixed_polygon = polygon.buffer(0)
                    if fixed_polygon.is_valid and hasattr(fixed_polygon, 'area') and fixed_polygon.area > 1e-6:
                        polygon = fixed_polygon
                        print(f"Successfully fixed invalid polygon")
                    else:
                        # Try simplification if buffer doesn't work
                        simplified_polygon = polygon.simplify(0.1, preserve_topology=True)
                        if simplified_polygon.is_valid and simplified_polygon.area > 1e-6:
                            polygon = simplified_polygon
                            print(f"Successfully simplified invalid polygon")
                        else:
                            print(f"Warning: Could not fix invalid polygon")
                            return None
                except Exception as e:
                    print(f"Warning: Failed to fix invalid polygon: {e}")
                    return None
            
            if polygon.area > 1e-6:  # Minimum area threshold
                print(f"Created valid polygon: area={polygon.area:.1f}, points={len(cleaned_points)}")
                return polygon
            else:
                print(f"Warning: Polygon area too small: {polygon.area}")
                return None
                
        except Exception as e:
            print(f"Warning: Failed to create polygon from path points: {e}")
            return None
    
    def _parse_with_hole_detection(self, file_path: str) -> List[Polygon]:
        """Parse SVG with hole detection based on fill colors and containment."""
        try:
            tree = ET.parse(file_path)
            root = tree.getroot()
            
            # Handle namespaces
            namespaces = {}
            if root.tag.startswith('{'):
                ns_uri = root.tag.split('}')[0][1:]  # Extract namespace URI
                namespaces['svg'] = ns_uri
                print(f"Detected SVG namespace: {ns_uri}")
            
            # Parse CSS styles to understand class-based fills
            css_styles = self._parse_css_styles(root, namespaces)
            
            # Extract all shapes with their fill information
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
            
            # Parse paths (FIXED NAMESPACE HANDLING!)
            path_elements = []
            if namespaces:
                # Try with namespace
                path_elements = root.findall('.//svg:path', namespaces)
                print(f"Found {len(path_elements)} paths with namespace")
            else:
                # Try without namespace
                path_elements = root.findall('.//path')
                print(f"Found {len(path_elements)} paths without namespace")
            
            for path_elem in path_elements:
                polygon = self._path_element_to_polygon(path_elem)
                if polygon:
                    fill = self._get_element_fill(path_elem, css_styles)
                    shapes_info.append({
                        'polygon': polygon,
                        'fill': fill,
                        'is_hole': self._is_hole_fill(fill),
                        'element': 'path'
                    })
            
            # Parse polygons (NEW!)
            for poly_elem in root.findall('.//polygon', namespaces) + root.findall('.//svg:polygon', namespaces):
                polygon = self._polygon_element_to_polygon(poly_elem)
                if polygon:
                    fill = self._get_element_fill(poly_elem, css_styles)
                    shapes_info.append({
                        'polygon': polygon,
                        'fill': fill,
                        'is_hole': self._is_hole_fill(fill),
                        'element': 'polygon'
                    })
            
            # Parse polylines (NEW!)
            for polyline_elem in root.findall('.//polyline', namespaces) + root.findall('.//svg:polyline', namespaces):
                polygon = self._polyline_element_to_polygon(polyline_elem)
                if polygon:
                    fill = self._get_element_fill(polyline_elem, css_styles)
                    shapes_info.append({
                        'polygon': polygon,
                        'fill': fill,
                        'is_hole': self._is_hole_fill(fill),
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
    
    def _parse_css_styles(self, root, namespaces: dict) -> dict:
        """Parse CSS styles from SVG to understand class-based fills."""
        css_styles = {}
        
        try:
            # Find style elements
            style_elements = []
            if namespaces:
                style_elements = root.findall('.//svg:style', namespaces)
            else:
                style_elements = root.findall('.//style')
            
            print(f"Found {len(style_elements)} style elements")
            
            for style_elem in style_elements:
                if style_elem.text:
                    css_text = style_elem.text
                    
                    # Simple CSS parser for class definitions
                    lines = css_text.split('\n')
                    current_class = None
                    
                    for line in lines:
                        line = line.strip()
                        
                        # Look for class definitions like ".st0{...}"
                        if line.startswith('.') and '{' in line:
                            class_name = line.split('{')[0].strip()[1:]  # Remove the '.'
                            current_class = class_name
                            css_styles[current_class] = {}
                            
                            # Parse properties in the same line
                            if '}' in line:
                                props_text = line.split('{')[1].split('}')[0]
                                self._parse_css_properties(props_text, css_styles[current_class])
                                current_class = None
                        
                        # Look for properties on separate lines
                        elif current_class and (':' in line):
                            self._parse_css_properties(line, css_styles[current_class])
                        
                        # End of class definition
                        elif current_class and '}' in line:
                            if ':' in line:
                                props_text = line.split('}')[0]
                                self._parse_css_properties(props_text, css_styles[current_class])
                            current_class = None
            
            print(f"Parsed CSS styles: {list(css_styles.keys())}")
            for class_name, props in css_styles.items():
                print(f"  .{class_name}: {props}")
            
        except Exception as e:
            print(f"Warning: Failed to parse CSS styles: {e}")
        
        return css_styles
    
    def _parse_css_properties(self, props_text: str, props_dict: dict):
        """Parse CSS properties from text."""
        try:
            # Split by semicolon and parse each property
            for prop in props_text.split(';'):
                prop = prop.strip()
                if ':' in prop:
                    key, value = prop.split(':', 1)
                    props_dict[key.strip()] = value.strip()
        except Exception as e:
            print(f"Warning: Failed to parse CSS property '{props_text}': {e}")
    
    def _get_element_fill(self, element, css_styles: dict) -> str:
        """Get the effective fill for an element, considering CSS classes."""
        
        # First check for direct fill attribute
        direct_fill = element.get('fill')
        if direct_fill:
            return direct_fill.lower()
        
        # Check for CSS class
        css_class = element.get('class')
        if css_class and css_class in css_styles:
            class_props = css_styles[css_class]
            if 'fill' in class_props:
                return class_props['fill'].lower()
        
        # For heron files, if no fill is specified, assume it's a solid shape
        # since they use stroke-only styling
        return 'black'  # Default to solid
    
    def _is_hole_fill(self, fill: str) -> bool:
        """Determine if a fill value indicates a hole."""
        fill = fill.lower()
        # For stroke-only graphics (fill=none), treat as solid, not hole
        # Only explicit white fills should be holes
        return fill in ['white', '#ffffff', '#fff']
    
    def _path_element_to_polygon(self, path_elem) -> Polygon:
        """Convert SVG path element to polygon using multiple fallback methods."""
        try:
            path_data = path_elem.get('d', '')
            if not path_data:
                print(f"Warning: Path element has no 'd' attribute")
                return None
            
            print(f"Attempting to parse path: {len(path_data)} characters")
            
            # Method 1: Try svgpathtools (preferred)
            polygon = self._try_svgpathtools_parsing(path_data)
            if polygon:
                print(f"Successfully parsed path with svgpathtools: area={polygon.area:.1f}")
                return polygon
            
            # Method 2: Try simple path parsing for basic shapes
            polygon = self._try_simple_path_parsing(path_data)
            if polygon:
                print(f"Successfully parsed path with simple parser: area={polygon.area:.1f}")
                return polygon
            
            # Method 3: Try bounding box approximation for complex paths
            polygon = self._try_bounding_box_approximation(path_elem)
            if polygon:
                print(f"Successfully approximated path with bounding box: area={polygon.area:.1f}")
                return polygon
            
            print(f"Warning: All path parsing methods failed for path: {path_data[:100]}...")
            return None
            
        except Exception as e:
            print(f"Warning: Failed to parse path element: {e}")
            return None
    
    def _try_svgpathtools_parsing(self, path_data: str) -> Polygon:
        """Try parsing with svgpathtools."""
        try:
            from svgpathtools import parse_path
            path = parse_path(path_data)
            return self._path_to_polygon(path)
        except ImportError:
            print(f"Warning: svgpathtools not available")
            return None
        except Exception as e:
            print(f"Warning: svgpathtools failed: {e}")
            return None
    
    def _try_simple_path_parsing(self, path_data: str) -> Polygon:
        """Try parsing simple rectangular paths manually."""
        try:
            # Look for simple rectangular paths like "M x,y v h v h z"
            path_data = path_data.strip()
            
            # Pattern for simple rectangles: M x,y v height h width v -height h -width z
            if path_data.count('M') == 1 and path_data.count('z') >= 1:
                # Extract the first moveto command
                if path_data.startswith('M'):
                    # Simple parser for basic rectangular paths
                    commands = path_data.replace(',', ' ').split()
                    
                    if len(commands) >= 3:
                        try:
                            # Parse M x y
                            x = float(commands[1])
                            y = float(commands[2])
                            
                            # Look for simple rectangular pattern
                            if 'v' in path_data and 'h' in path_data:
                                # Try to extract width and height from the path
                                # This is a simplified parser for basic rectangles
                                
                                # Find v and h commands
                                v_values = []
                                h_values = []
                                
                                for i, cmd in enumerate(commands):
                                    if cmd == 'v' and i + 1 < len(commands):
                                        try:
                                            v_values.append(float(commands[i + 1]))
                                        except:
                                            pass
                                    elif cmd == 'h' and i + 1 < len(commands):
                                        try:
                                            h_values.append(float(commands[i + 1]))
                                        except:
                                            pass
                                
                                if len(v_values) >= 2 and len(h_values) >= 2:
                                    # Assume it's a rectangle
                                    width = abs(h_values[0])
                                    height = abs(v_values[0])
                                    
                                    if width > 0 and height > 0:
                                        points = [
                                            (x, y),
                                            (x + width, y),
                                            (x + width, y + height),
                                            (x, y + height),
                                            (x, y)
                                        ]
                                        
                                        polygon = Polygon(points)
                                        if polygon.is_valid:
                                            return polygon
                        except:
                            pass
            
            return None
            
        except Exception as e:
            print(f"Warning: Simple path parsing failed: {e}")
            return None
    
    def _try_bounding_box_approximation(self, path_elem) -> Polygon:
        """Create a bounding box approximation for complex paths."""
        try:
            # Get the root SVG element by traversing up the tree
            svg_root = path_elem
            while svg_root is not None:
                if svg_root.tag.endswith('svg'):
                    break
                # Use getparent() if available, otherwise try parent
                if hasattr(svg_root, 'getparent'):
                    svg_root = svg_root.getparent()
                else:
                    # Fallback: find root through the tree
                    tree = path_elem
                    while hasattr(tree, 'getparent') and tree.getparent() is not None:
                        tree = tree.getparent()
                    svg_root = tree
                    break
            
            if svg_root is None:
                return None
            
            # Try to get viewBox
            viewbox = svg_root.get('viewBox')
            if viewbox:
                try:
                    vb_parts = viewbox.split()
                    if len(vb_parts) == 4:
                        vb_x = float(vb_parts[0])
                        vb_y = float(vb_parts[1])
                        vb_width = float(vb_parts[2])
                        vb_height = float(vb_parts[3])
                        
                        # Create a polygon covering most of the viewBox
                        margin = min(vb_width, vb_height) * 0.05  # 5% margin
                        points = [
                            (vb_x + margin, vb_y + margin),
                            (vb_x + vb_width - margin, vb_y + margin),
                            (vb_x + vb_width - margin, vb_y + vb_height - margin),
                            (vb_x + margin, vb_y + vb_height - margin),
                            (vb_x + margin, vb_y + margin)
                        ]
                        
                        polygon = Polygon(points)
                        if polygon.is_valid and polygon.area > 0:
                            print(f"Using bounding box approximation for complex path: area={polygon.area:.1f}")
                            return polygon
                except Exception as e:
                    print(f"Warning: Failed to parse viewBox '{viewbox}': {e}")
            
            return None
            
        except Exception as e:
            print(f"Warning: Bounding box approximation failed: {e}")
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
