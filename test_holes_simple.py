#!/usr/bin/env python3
"""
Simple test for hole processing logic without external dependencies.
Tests the containment hierarchy building logic.
"""

def test_containment_logic():
    """Test the containment detection logic."""
    
    print("=== Testing Containment Logic ===")
    
    # Mock polygon class for testing
    class MockPolygon:
        def __init__(self, bounds, area):
            self.bounds = bounds  # (minx, miny, maxx, maxy)
            self.area = area
        
        def contains_point(self, x, y):
            """Check if point is inside this polygon."""
            minx, miny, maxx, maxy = self.bounds
            return minx <= x <= maxx and miny <= y <= maxy
        
        def contains(self, other):
            """Check if this polygon contains another."""
            # Simple bounding box containment test
            minx1, miny1, maxx1, maxy1 = self.bounds
            minx2, miny2, maxx2, maxy2 = other.bounds
            return (minx1 <= minx2 and miny1 <= miny2 and 
                    maxx1 >= maxx2 and maxy1 >= maxy2 and
                    self.area > other.area)
    
    # Test case: Donut shape (outer ring with hole)
    outer = MockPolygon((0, 0, 10, 10), 100)  # 10x10 square
    inner = MockPolygon((3, 3, 7, 7), 16)     # 4x4 square inside
    
    print(f"Outer polygon: bounds={outer.bounds}, area={outer.area}")
    print(f"Inner polygon: bounds={inner.bounds}, area={inner.area}")
    print(f"Outer contains inner: {outer.contains(inner)}")
    print(f"Inner contains outer: {inner.contains(outer)}")
    
    # Test case: Three nested levels
    level1 = MockPolygon((0, 0, 20, 20), 400)   # Outermost
    level2 = MockPolygon((2, 2, 18, 18), 256)   # Middle (hole)
    level3 = MockPolygon((8, 8, 12, 12), 16)    # Innermost (solid again)
    
    print(f"\nThree-level nesting:")
    print(f"Level 1 contains Level 2: {level1.contains(level2)}")
    print(f"Level 1 contains Level 3: {level1.contains(level3)}")
    print(f"Level 2 contains Level 3: {level2.contains(level3)}")
    
    # Build hierarchy manually
    polygons = [level1, level2, level3]
    hierarchy = []
    
    for i in range(len(polygons)):
        parents = []
        for j in range(len(polygons)):
            if i != j and polygons[j].contains(polygons[i]):
                parents.append(j)
        hierarchy.append(parents)
    
    print(f"\nHierarchy (parents of each polygon):")
    for i, parents in enumerate(hierarchy):
        print(f"  Polygon {i}: parents = {parents}")
    
    # Expected results:
    # Polygon 0 (level1): parents = [] (root)
    # Polygon 1 (level2): parents = [0] (contained by level1)
    # Polygon 2 (level3): parents = [0, 1] (contained by both level1 and level2)
    
    # Find direct parents (remove indirect containments)
    for i in range(len(hierarchy)):
        if len(hierarchy[i]) > 1:
            # Sort by area (smaller containers are more direct)
            hierarchy[i].sort(key=lambda idx: polygons[idx].area)
            
            # Keep only the smallest container that contains this polygon
            direct_parents = [hierarchy[i][0]]  # Start with the smallest
            
            hierarchy[i] = direct_parents
    
    print(f"\nDirect hierarchy (after removing indirect containments):")
    for i, parents in enumerate(hierarchy):
        print(f"  Polygon {i}: direct parents = {parents}")
    
    # Expected after cleanup:
    # Polygon 0: parents = [] (root)
    # Polygon 1: parents = [0] (directly contained by level1)
    # Polygon 2: parents = [1] (directly contained by level2, not level1)
    
    # Determine solid vs hole based on even-odd rule
    print(f"\nEven-odd rule application:")
    
    def calculate_depth(polygon_idx, hierarchy):
        """Calculate nesting depth of a polygon."""
        if not hierarchy[polygon_idx]:
            return 0
        parent_idx = hierarchy[polygon_idx][0]
        return 1 + calculate_depth(parent_idx, hierarchy)
    
    for i, parents in enumerate(hierarchy):
        depth = calculate_depth(i, hierarchy)
        is_solid = (depth % 2 == 0)  # Even depth = solid, odd depth = hole
        print(f"  Polygon {i}: depth={depth}, is_solid={is_solid}")
    
    print("\n✅ Containment logic test completed!")

if __name__ == "__main__":
    test_containment_logic()
