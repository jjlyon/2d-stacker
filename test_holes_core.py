#!/usr/bin/env python3
"""
Test core holes logic without external dependencies.
This will help identify if the issue is in the logic or integration.
"""

def test_core_holes_logic():
    """Test the core hole processing logic with mock objects."""
    
    print("=== Testing Core Holes Logic ===")
    
    # Mock Polygon class
    class MockPolygon:
        def __init__(self, bounds, area, name=""):
            self.bounds = bounds  # (minx, miny, maxx, maxy)
            self.area = area
            self.name = name
            self.interiors = []  # Will be set if this becomes a polygon with holes
            
        def contains(self, other):
            """Simple bounding box containment."""
            minx1, miny1, maxx1, maxy1 = self.bounds
            minx2, miny2, maxx2, maxy2 = other.bounds
            return (minx1 < minx2 and miny1 < miny2 and 
                    maxx1 > maxx2 and maxy1 > maxy2)
        
        def __str__(self):
            return f"{self.name}(area={self.area}, bounds={self.bounds})"
    
    # Mock ReliefGenerator methods
    class MockReliefGenerator:
        def __init__(self):
            self.config = {
                'processing': {
                    'min_area_threshold': 0.1,
                    'process_holes': True
                }
            }
        
        def _polygon_contains(self, outer, inner):
            return outer.contains(inner)
        
        def _build_containment_hierarchy(self, polygons):
            """Build hierarchy showing which polygons contain which others."""
            n = len(polygons)
            hierarchy = [[] for _ in range(n)]
            
            for i in range(n):
                for j in range(n):
                    if i != j and self._polygon_contains(polygons[j], polygons[i]):
                        hierarchy[i].append(j)
            
            # Remove indirect containments (keep only direct parents)
            for i in range(n):
                if len(hierarchy[i]) > 1:
                    # Sort by area (smaller containers are more direct)
                    hierarchy[i].sort(key=lambda idx: polygons[idx].area)
                    # Keep only the smallest container
                    hierarchy[i] = [hierarchy[i][0]]
            
            return hierarchy
        
        def _process_holes_even_odd(self, polygons):
            """Process polygons to handle holes using even-odd rule."""
            if len(polygons) <= 1:
                return polygons
            
            print(f"Processing {len(polygons)} polygons for holes...")
            
            # Build containment hierarchy
            hierarchy = self._build_containment_hierarchy(polygons)
            
            # Calculate depth for each polygon
            def calculate_depth(polygon_idx):
                if not hierarchy[polygon_idx]:
                    return 0
                parent_idx = hierarchy[polygon_idx][0]
                return 1 + calculate_depth(parent_idx)
            
            # Separate polygons by depth and solid/hole status
            polygon_info = []
            for i, polygon in enumerate(polygons):
                depth = calculate_depth(i)
                is_solid = (depth % 2 == 0)  # Even depth = solid, odd depth = hole
                polygon_info.append({
                    'index': i,
                    'polygon': polygon,
                    'depth': depth,
                    'is_solid': is_solid,
                    'parent': hierarchy[i][0] if hierarchy[i] else None
                })
            
            # Debug output
            for info in polygon_info:
                print(f"  {info['polygon']}: depth={info['depth']}, solid={info['is_solid']}, parent={info['parent']}")
            
            # Build result polygons with holes
            result_polygons = []
            
            # Find all solid polygons (even depth)
            solid_polygons = [info for info in polygon_info if info['is_solid']]
            
            for solid_info in solid_polygons:
                solid_polygon = solid_info['polygon']
                
                # Find all holes that belong to this solid polygon
                holes = []
                for hole_info in polygon_info:
                    if (not hole_info['is_solid'] and  # It's a hole
                        hole_info['parent'] == solid_info['index']):  # Direct child of this solid
                        holes.append(hole_info['polygon'])
                
                # Simulate creating polygon with holes
                if holes:
                    # Create a mock polygon with holes
                    polygon_with_holes = MockPolygon(solid_polygon.bounds, solid_polygon.area, f"{solid_polygon.name}_with_holes")
                    polygon_with_holes.interiors = holes  # Mock the holes
                    result_polygons.append(polygon_with_holes)
                    print(f"  Created {solid_polygon.name} with {len(holes)} holes")
                else:
                    result_polygons.append(solid_polygon)
            
            print(f"Processed into {len(result_polygons)} polygons with holes")
            return result_polygons
    
    # Test Case 1: Simple donut (outer square with inner square hole)
    print("\n--- Test Case 1: Simple Donut ---")
    outer_square = MockPolygon((20, 20, 180, 180), 25600, "outer_square")  # 160x160
    inner_square = MockPolygon((60, 60, 140, 140), 6400, "inner_square")   # 80x80
    
    generator = MockReliefGenerator()
    result1 = generator._process_holes_even_odd([outer_square, inner_square])
    
    print(f"Result: {len(result1)} polygons")
    for poly in result1:
        holes_count = len(poly.interiors) if hasattr(poly, 'interiors') else 0
        print(f"  {poly} - holes: {holes_count}")
    
    # Test Case 2: Three-level nesting
    print("\n--- Test Case 2: Three-Level Nesting ---")
    level1 = MockPolygon((0, 0, 100, 100), 10000, "level1")      # Outermost
    level2 = MockPolygon((10, 10, 90, 90), 6400, "level2")       # Middle (hole)
    level3 = MockPolygon((40, 40, 60, 60), 400, "level3")        # Innermost (solid)
    
    result2 = generator._process_holes_even_odd([level1, level2, level3])
    
    print(f"Result: {len(result2)} polygons")
    for poly in result2:
        holes_count = len(poly.interiors) if hasattr(poly, 'interiors') else 0
        print(f"  {poly} - holes: {holes_count}")
    
    # Test Case 3: Multiple holes in one solid
    print("\n--- Test Case 3: Multiple Holes ---")
    big_outer = MockPolygon((0, 0, 200, 100), 20000, "big_outer")
    hole1 = MockPolygon((20, 20, 60, 60), 1600, "hole1")
    hole2 = MockPolygon((120, 20, 160, 60), 1600, "hole2")
    
    result3 = generator._process_holes_even_odd([big_outer, hole1, hole2])
    
    print(f"Result: {len(result3)} polygons")
    for poly in result3:
        holes_count = len(poly.interiors) if hasattr(poly, 'interiors') else 0
        print(f"  {poly} - holes: {holes_count}")
    
    print(f"\n✅ Core logic test completed!")
    
    # Summary
    expected_holes = [1, 1, 2]  # Expected holes for each test case
    actual_holes = []
    
    for i, result in enumerate([result1, result2, result3], 1):
        holes_found = sum(len(poly.interiors) if hasattr(poly, 'interiors') else 0 for poly in result)
        actual_holes.append(holes_found)
        expected = expected_holes[i-1]
        status = "✅" if holes_found == expected else "❌"
        print(f"Test {i}: Expected {expected} holes, found {holes_found} {status}")

if __name__ == "__main__":
    test_core_holes_logic()
