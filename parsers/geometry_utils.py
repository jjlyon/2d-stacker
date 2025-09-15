"""Geometry utilities for polygon processing and validation."""

from typing import List, Optional
from shapely.geometry import Polygon


class GeometryUtils:
    """Utilities for polygon processing and validation."""
    
    @staticmethod
    def clean_points(points: List) -> List:
        """Clean and deduplicate points."""
        if not points:
            return []
        
        cleaned = []
        for point in points:
            if isinstance(point, (list, tuple)) and len(point) >= 2:
                x, y = float(point[0]), float(point[1])
                
                # Skip duplicate consecutive points
                if not cleaned or (abs(x - cleaned[-1][0]) > 1e-10 or abs(y - cleaned[-1][1]) > 1e-10):
                    cleaned.append((x, y))
        
        # Ensure we have at least 3 points for a valid polygon
        if len(cleaned) < 3:
            return []
        
        # Close polygon if not already closed
        if cleaned[0] != cleaned[-1]:
            cleaned.append(cleaned[0])
        
        return cleaned
    
    @staticmethod
    def repair_polygon(polygon: Polygon) -> Optional[Polygon]:
        """Repair invalid polygon."""
        if polygon.is_valid:
            return polygon
        
        try:
            # Try buffer(0) to fix self-intersections
            repaired = polygon.buffer(0)
            if repaired.is_valid and hasattr(repaired, 'area') and repaired.area > 0.01:
                if hasattr(repaired, 'geoms'):
                    # MultiPolygon - return largest component
                    largest = max(repaired.geoms, key=lambda p: p.area)
                    return largest if largest.area > 0.01 else None
                else:
                    return repaired
        except:
            pass
        
        return None
    
    @staticmethod
    def is_good_polygon(polygon) -> bool:
        """Check if polygon is good for use."""
        if not polygon:
            return False
        
        try:
            return (hasattr(polygon, 'is_valid') and polygon.is_valid and 
                   hasattr(polygon, 'area') and polygon.area > 0.01)
        except:
            return False
