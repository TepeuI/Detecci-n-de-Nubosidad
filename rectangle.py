"""
Rectangle class and utility functions for geometric operations.
Migrated from Python 2.7 to Python 3.x compatibility.
"""

class Rectangle:
    """A rectangle class for geometric operations with intersection and containment methods."""
    
    def __init__(self, x=0, y=0, w=0, h=0):
        """Initialize the rectangle with x, y, w, h coordinates and dimensions."""
        self.x = x
        self.y = y
        self.w = w
        self.h = h
    
    def Contains(self, x, y):
        """Determines if this rectangle contains the given point (x, y)."""
        return (x >= self.x and y >= self.y and 
                x < self.x + self.w and y < self.y + self.h)
    
    def ContainsRect(self, rect):
        """Determines if rect is entirely contained within this rectangle."""
        return (rect.x >= self.x and 
                rect.y >= self.y and 
                rect.x + rect.w <= self.x + self.w and 
                rect.y + rect.h <= self.y + self.h)
    
    def Intersects(self, rect):
        """Determines if rect intersects this rectangle."""
        return (self.Contains(rect.x, rect.y) or 
                self.Contains(rect.x + rect.w, rect.y) or 
                self.Contains(rect.x, rect.y + rect.h) or 
                self.Contains(rect.x + rect.w, rect.y + rect.h) or 
                rect.Contains(self.x, self.y) or 
                rect.Contains(self.x + self.w, self.y) or 
                rect.Contains(self.x, self.y + self.h) or 
                rect.Contains(self.x + self.w, self.y + self.h))
    
    def GetIntersection(self, rect):
        """
        Finds a rectangle that is the intersection rectangle
        of rect and this rectangle. Returns None if no intersection.
        """
        if not self.Intersects(rect):
            return None
        
        x1 = max(self.x, rect.x)
        y1 = max(self.y, rect.y)
        
        x2 = min(self.x + self.w, rect.x + rect.w)
        y2 = min(self.y + self.h, rect.y + rect.h)
        
        w = x2 - x1
        h = y2 - y1
        
        return Rectangle(x1, y1, w, h)
    
    def GetPoint(self):
        """
        Returns the tuple (x, y) where x and y are the coordinates
        of the upper-left corner of this rectangle.
        """
        return (self.x, self.y)
    
    def GetOppositePoint(self):
        """
        Returns the tuple (x, y) where x and y are the coordinates
        of the lower-right corner of this rectangle.
        """
        return (self.x + self.w, self.y + self.h)
    
    def GetArea(self):
        """Returns the area of this rectangle."""
        return self.w * self.h
    
    def __str__(self):
        """String representation of the rectangle."""
        return "[%d, %d, %d, %d]" % (self.x, self.y, self.w, self.h)


def CombineRects(rects, areaThreshold):
    """
    Combines rectangles in a list of rectangles (rects) if
    two rectangles intersect by an area greater than
    or equal to 0 < areaThreshold <= 1
    
    Arguments:
    rects - list of Rectangle objects
    areaThreshold - float between 0 and 1 representing the minimum overlap ratio
    
    Returns:
    list of combined Rectangle objects
    """
    if not rects or len(rects) <= 1:
        return rects
    
    i = 0
    
    while i < len(rects):
        j = i + 1
        
        while j < len(rects):
            intersectRect = rects[i].GetIntersection(rects[j])
            
            if intersectRect is not None:
                area1 = rects[i].GetArea()
                area2 = rects[j].GetArea()
                area = min(area1, area2)
                threshold = area * areaThreshold
                
                intersect_area = intersectRect.GetArea()
                
                if intersect_area > threshold:
                    # Remove both rectangles and add their union
                    rect1 = rects.pop(j)
                    rect2 = rects.pop(i)
                    
                    # Create union rectangle
                    min_x = min(rect1.x, rect2.x)
                    min_y = min(rect1.y, rect2.y)
                    max_x = max(rect1.x + rect1.w, rect2.x + rect2.w)
                    max_y = max(rect1.y + rect1.h, rect2.y + rect2.h)
                    
                    union_rect = Rectangle(min_x, min_y, max_x - min_x, max_y - min_y)
                    rects.append(union_rect)
                    
                    # Recursively combine rectangles
                    return CombineRects(rects, areaThreshold)
            
            j += 1
        
        i += 1
    
    return rects