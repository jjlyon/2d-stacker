"""CSS and style handling for SVG parsing."""

from typing import Dict


class SVGStyleParser:
    """Parser for SVG CSS styles and fill detection."""
    
    def parse_css_styles(self, root) -> Dict[str, Dict[str, str]]:
        """Parse CSS styles from SVG."""
        css_styles = {}
        
        # Find style elements
        for style_elem in root.findall('.//{http://www.w3.org/2000/svg}style'):
            if style_elem.text:
                lines = style_elem.text.strip().split('\n')
                current_class = None
                
                for line in lines:
                    line = line.strip()
                    if line.startswith('.') and '{' in line:
                        class_name = line.split('{')[0].strip()[1:]
                        
                        if '}' in line:
                            # Single line style
                            style_content = line.split('{')[1].split('}')[0]
                            props = {}
                            for prop in style_content.split(';'):
                                if ':' in prop:
                                    key, value = prop.split(':', 1)
                                    props[key.strip()] = value.strip()
                            
                            css_styles[class_name] = props
        
        return css_styles
    
    def get_element_fill(self, element, css_styles: Dict[str, Dict[str, str]]) -> str:
        """Get effective fill for an element."""
        # Direct fill attribute
        fill = element.get('fill', 'default')
        if fill != 'default':
            return fill
        
        # CSS class fill
        css_class = element.get('class', '')
        if css_class and css_class in css_styles:
            css_fill = css_styles[css_class].get('fill', 'default')
            if css_fill != 'default':
                return css_fill
        
        # Default to none for stroke-only graphics
        return 'none'
    
    def is_hole_fill(self, fill: str) -> bool:
        """Determine if fill indicates a hole - FIXED for stroke-only graphics."""
        if not fill:
            return False
        
        # 'none' fill means stroke-only graphics = solid geometry (NOT a hole)
        if fill.lower() == 'none':
            return False
        
        # White fills indicate holes
        fill_lower = fill.lower()
        return fill_lower in ['white', '#ffffff', '#fff']
