"""SVG element parsers for basic shapes (rect, circle, ellipse)."""

import numpy as np
from typing import Optional
from shapely.geometry import Polygon


class SVGElementParser:
    """Parser for basic SVG elements like rect, circle, ellipse."""
    
    def __init__(self, scale_factor: float = 1.0):
        self.scale_factor = scale_factor
    
    def rect_to_polygon(self, rect) -> Optional[Polygon]:
        """Convert rectangle element to polygon."""
        try:
            x = float(rect.get('x', 0)) * self.scale_factor
            y = float(rect.get('y', 0)) * self.scale_factor
            width = float(rect.get('width', 0)) * self.scale_factor
            height = float(rect.get('height', 0)) * self.scale_factor
            
            if width <= 0 or height <= 0:
                return None
            
            # Create rectangle polygon (clockwise)
            coords = [
                (x, y),
                (x + width, y),
                (x + width, y + height),
                (x, y + height),
                (x, y)  # Close the polygon
            ]
            
            polygon = Polygon(coords)
            return polygon if polygon.is_valid and polygon.area > 0.01 else None
            
        except (ValueError, TypeError):
            return None
    
    def circle_to_polygon(self, circle, num_points: int = 32) -> Optional[Polygon]:
        """Convert circle element to polygon."""
        try:
            cx = float(circle.get('cx', 0)) * self.scale_factor
            cy = float(circle.get('cy', 0)) * self.scale_factor
            r = float(circle.get('r', 0)) * self.scale_factor
            
            if r <= 0:
                return None
            
            # Generate circle points
            points = []
            for i in range(num_points):
                angle = 2 * np.pi * i / num_points
                x = cx + r * np.cos(angle)
                y = cy + r * np.sin(angle)
                points.append((x, y))
            
            # Close the polygon
            points.append(points[0])
            
            polygon = Polygon(points)
            return polygon if polygon.is_valid and polygon.area > 0.01 else None
            
        except (ValueError, TypeError):
            return None
    
    def ellipse_to_polygon(self, ellipse, num_points: int = 32) -> Optional[Polygon]:
        """Convert ellipse element to polygon."""
        try:
            cx = float(ellipse.get('cx', 0)) * self.scale_factor
            cy = float(ellipse.get('cy', 0)) * self.scale_factor
            rx = float(ellipse.get('rx', 0)) * self.scale_factor
            ry = float(ellipse.get('ry', 0)) * self.scale_factor
            
            if rx <= 0 or ry <= 0:
                return None
            
            # Generate ellipse points
            points = []
            for i in range(num_points):
                angle = 2 * np.pi * i / num_points
                x = cx + rx * np.cos(angle)
                y = cy + ry * np.sin(angle)
                points.append((x, y))
            
            # Close the polygon
            points.append(points[0])
            
            polygon = Polygon(points)
            return polygon if polygon.is_valid and polygon.area > 0.01 else None
            
        except (ValueError, TypeError):
            return None
