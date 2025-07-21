"""DXF file parser for extracting 2D polygons."""

import ezdxf
from typing import List
import numpy as np
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union


class DXFParser:
    """Parser for DXF files to extract polygon shapes."""
    
    def __init__(self):
        self.scale_factor = 1.0
    
    def parse(self, file_path: str) -> List[Polygon]:
        """Parse DXF file and return list of Polygon objects."""
        try:
            doc = ezdxf.readfile(file_path)
            msp = doc.modelspace()
            
            polygons = []
            
            # Process different entity types
            for entity in msp:
                polygon = self._entity_to_polygon(entity)
                if polygon and polygon.is_valid:
                    polygons.append(polygon)
            
            return polygons
            
        except Exception as e:
            print(f"Error parsing DXF file {file_path}: {e}")
            return []
    
    def _entity_to_polygon(self, entity) -> Polygon:
        """Convert DXF entity to Shapely polygon."""
        entity_type = entity.dxftype()
        
        try:
            if entity_type == 'LWPOLYLINE':
                return self._lwpolyline_to_polygon(entity)
            elif entity_type == 'POLYLINE':
                return self._polyline_to_polygon(entity)
            elif entity_type == 'CIRCLE':
                return self._circle_to_polygon(entity)
            elif entity_type == 'ARC':
                return self._arc_to_polygon(entity)
            elif entity_type == 'ELLIPSE':
                return self._ellipse_to_polygon(entity)
            elif entity_type == 'SPLINE':
                return self._spline_to_polygon(entity)
            elif entity_type == 'LINE':
                # Lines don't form polygons by themselves
                return None
            elif entity_type == 'HATCH':
                return self._hatch_to_polygon(entity)
            else:
                print(f"Unsupported entity type: {entity_type}")
                return None
                
        except Exception as e:
            print(f"Error converting {entity_type} to polygon: {e}")
            return None
    
    def _lwpolyline_to_polygon(self, entity) -> Polygon:
        """Convert LWPOLYLINE to polygon."""
        points = []
        
        for point in entity.get_points():
            # LWPOLYLINE points are (x, y, start_width, end_width, bulge)
            points.append((point[0], point[1]))
        
        if len(points) < 3:
            return None
        
        # Close polygon if not already closed
        if entity.closed or (len(points) > 2 and points[0] == points[-1]):
            if points[0] != points[-1]:
                points.append(points[0])
            return Polygon(points)
        
        return None
    
    def _polyline_to_polygon(self, entity) -> Polygon:
        """Convert POLYLINE to polygon."""
        points = []
        
        for vertex in entity.vertices:
            points.append((vertex.dxf.location.x, vertex.dxf.location.y))
        
        if len(points) < 3:
            return None
        
        # Close polygon if not already closed
        if entity.is_closed or (len(points) > 2 and points[0] == points[-1]):
            if points[0] != points[-1]:
                points.append(points[0])
            return Polygon(points)
        
        return None
    
    def _circle_to_polygon(self, entity, num_points: int = 32) -> Polygon:
        """Convert CIRCLE to polygon."""
        center = entity.dxf.center
        radius = entity.dxf.radius
        
        if radius <= 0:
            return None
        
        points = []
        for i in range(num_points):
            angle = 2 * np.pi * i / num_points
            x = center.x + radius * np.cos(angle)
            y = center.y + radius * np.sin(angle)
            points.append((x, y))
        
        points.append(points[0])  # Close the polygon
        return Polygon(points)
    
    def _arc_to_polygon(self, entity, num_points: int = 16) -> Polygon:
        """Convert ARC to polygon (as a sector)."""
        center = entity.dxf.center
        radius = entity.dxf.radius
        start_angle = np.radians(entity.dxf.start_angle)
        end_angle = np.radians(entity.dxf.end_angle)
        
        if radius <= 0:
            return None
        
        # Create sector polygon (arc + lines to center)
        points = [(center.x, center.y)]  # Start at center
        
        # Add arc points
        angle_diff = end_angle - start_angle
        if angle_diff < 0:
            angle_diff += 2 * np.pi
        
        for i in range(num_points + 1):
            angle = start_angle + (angle_diff * i / num_points)
            x = center.x + radius * np.cos(angle)
            y = center.y + radius * np.sin(angle)
            points.append((x, y))
        
        points.append(points[0])  # Close the polygon
        return Polygon(points)
    
    def _ellipse_to_polygon(self, entity, num_points: int = 32) -> Polygon:
        """Convert ELLIPSE to polygon."""
        center = entity.dxf.center
        major_axis = entity.dxf.major_axis
        ratio = entity.dxf.ratio  # minor axis ratio
        
        # Calculate semi-major and semi-minor axes
        major_length = np.linalg.norm([major_axis.x, major_axis.y])
        minor_length = major_length * ratio
        
        # Rotation angle of the ellipse
        rotation = np.arctan2(major_axis.y, major_axis.x)
        
        points = []
        for i in range(num_points):
            angle = 2 * np.pi * i / num_points
            
            # Ellipse in local coordinates
            local_x = major_length * np.cos(angle)
            local_y = minor_length * np.sin(angle)
            
            # Rotate and translate to world coordinates
            cos_rot = np.cos(rotation)
            sin_rot = np.sin(rotation)
            
            x = center.x + local_x * cos_rot - local_y * sin_rot
            y = center.y + local_x * sin_rot + local_y * cos_rot
            
            points.append((x, y))
        
        points.append(points[0])  # Close the polygon
        return Polygon(points)
    
    def _spline_to_polygon(self, entity, num_points: int = 50) -> Polygon:
        """Convert SPLINE to polygon by sampling points."""
        try:
            # Sample points along the spline
            points = []
            for i in range(num_points + 1):
                t = i / num_points
                point = entity.construction_tool().point(t)
                points.append((point.x, point.y))
            
            if len(points) < 3:
                return None
            
            # If spline is closed, make it a polygon
            if entity.closed or (points[0] == points[-1]):
                if points[0] != points[-1]:
                    points.append(points[0])
                return Polygon(points)
            
            return None
            
        except Exception as e:
            print(f"Error processing spline: {e}")
            return None
    
    def _hatch_to_polygon(self, entity) -> Polygon:
        """Convert HATCH boundary to polygon."""
        try:
            polygons = []
            
            for boundary_path in entity.paths:
                if boundary_path.path_type_flags & 2:  # External boundary
                    points = []
                    
                    for edge in boundary_path.edges:
                        if edge.EDGE_TYPE == 'LineEdge':
                            points.append((edge.start[0], edge.start[1]))
                        elif edge.EDGE_TYPE == 'ArcEdge':
                            # Sample points along the arc
                            center = edge.center
                            radius = edge.radius
                            start_angle = edge.start_angle
                            end_angle = edge.end_angle
                            
                            num_arc_points = 8
                            for i in range(num_arc_points):
                                angle = start_angle + (end_angle - start_angle) * i / (num_arc_points - 1)
                                x = center[0] + radius * np.cos(angle)
                                y = center[1] + radius * np.sin(angle)
                                points.append((x, y))
                    
                    if len(points) >= 3:
                        if points[0] != points[-1]:
                            points.append(points[0])
                        polygon = Polygon(points)
                        if polygon.is_valid:
                            polygons.append(polygon)
            
            if polygons:
                return unary_union(polygons)
            
            return None
            
        except Exception as e:
            print(f"Error processing hatch: {e}")
            return None
