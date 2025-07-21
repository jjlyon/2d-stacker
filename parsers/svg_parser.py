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
            
            if width <= 0 or height <= 0:
                return None
            
            points = [
                (x, y),
                (x + width, y),
                (x + width, y + height),
                (x, y + height),
                (x, y)  # Close the polygon
            ]
            
            return Polygon(points)
        except:
            return None
    
    def _circle_to_polygon(self, circle_elem, num_points: int = 32) -> Polygon:
        """Convert SVG circle to polygon."""
        try:
            cx = float(circle_elem.get('cx', 0))
            cy = float(circle_elem.get('cy', 0))
            r = float(circle_elem.get('r', 0))
            
            if r <= 0:
                return None
            
            points = []
            for i in range(num_points):
                angle = 2 * np.pi * i / num_points
                x = cx + r * np.cos(angle)
                y = cy + r * np.sin(angle)
                points.append((x, y))
            
            points.append(points[0])  # Close the polygon
            return Polygon(points)
        except:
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
