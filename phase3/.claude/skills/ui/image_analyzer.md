# Skill: image_analyzer

## Purpose
Analyze UI mockup images using vision capabilities to extract design elements, colors, layouts, and component styles for frontend generation.

## What This Skill Does

The image_analyzer skill uses Claude's (or GPT-4 Vision's) multimodal capabilities to:
1. **Identify visual elements** in UI mockups
2. **Extract color palettes** and themes
3. **Detect layout structures** and component hierarchy
4. **Recognize typography** (fonts, sizes, weights)
5. **Measure spacing and padding**
6. **Identify interaction patterns** (hover states, animations)

## Analysis Process

### Step 1: Image Input

Accept image in various formats:
```python
from pathlib import Path
from PIL import Image
import base64

def load_image(image_path: str) -> Image:
    """Load image from file path."""
    return Image.open(image_path)

def image_to_base64(image: Image) -> str:
    """Convert image to base64 for API calls."""
    import io
    buffered = io.BytesIO()
    image.save(buffered, format="PNG")
    return base64.b64encode(buffered.getvalue()).decode()
```

### Step 2: Vision API Analysis

Use Claude or GPT-4 Vision to analyze the image:

```python
import anthropic

def analyze_ui_mockup(image_path: str) -> dict:
    """
    Analyze UI mockup image to extract design elements.

    Args:
        image_path: Path to UI mockup image

    Returns:
        Dictionary with extracted design information

    Example:
        >>> result = analyze_ui_mockup("chat-mockup.png")
        >>> print(result["colors"]["primary"])
        '#3B82F6'
    """
    # Load image
    with open(image_path, "rb") as f:
        image_data = base64.b64encode(f.read()).decode()

    # Initialize Claude client
    client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

    # Analysis prompt
    analysis_prompt = """
Analyze this UI mockup image and extract the following design elements:

1. **Color Palette**
   - Primary colors (main brand colors)
   - Secondary colors (accent colors)
   - Background colors
   - Text colors (primary and secondary)
   - Border/divider colors
   - Provide exact hex codes if possible

2. **Layout Structure**
   - Overall layout type (chat interface, dashboard, etc.)
   - Main sections (header, content area, footer, sidebar)
   - Section heights/proportions
   - Content alignment

3. **Components**
   - Chat bubbles (shape, style, alignment)
   - Buttons (style, size, colors)
   - Input fields (style, border, padding)
   - Headers/navigation
   - Icons and their usage
   - Avatars (size, shape, placement)

4. **Typography**
   - Font families (estimate if not specified)
   - Font sizes for different elements
   - Font weights (regular, medium, bold)
   - Line heights
   - Text alignment

5. **Spacing**
   - Padding in components
   - Margins between elements
   - Gaps in layouts
   - Overall spacing system

6. **Visual Effects**
   - Shadows (box-shadow values)
   - Border radius (roundness of corners)
   - Gradients (if any)
   - Transparency/opacity
   - Blur effects

7. **Interaction Patterns**
   - Hover states (if visible)
   - Active states
   - Focus indicators
   - Animation suggestions

8. **Responsive Design**
   - Breakpoints visible
   - Mobile/tablet/desktop layouts
   - Adaptive elements

Provide the analysis in structured JSON format.
"""

    # Call Claude with vision
    message = client.messages.create(
        model="claude-3-5-sonnet-20241022",  # Claude with vision
        max_tokens=4000,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": "image/png",
                            "data": image_data
                        }
                    },
                    {
                        "type": "text",
                        "text": analysis_prompt
                    }
                ]
            }
        ]
    )

    # Parse response
    response_text = message.content[0].text

    # Extract JSON from response
    import json
    import re

    # Find JSON in response
    json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
    if json_match:
        design_data = json.loads(json_match.group())
    else:
        # Fallback: parse structured text response
        design_data = parse_text_response(response_text)

    return design_data
```

### Step 3: Structure Output

```python
from typing import Dict, List, Optional
from pydantic import BaseModel

class ColorPalette(BaseModel):
    """Extracted color palette."""
    primary: str
    secondary: Optional[str] = None
    background: str
    text_primary: str
    text_secondary: str
    border: Optional[str] = None
    accent: Optional[str] = None
    user_message: Optional[str] = None
    assistant_message: Optional[str] = None


class TypographySettings(BaseModel):
    """Typography extracted from mockup."""
    font_family: str
    sizes: Dict[str, str]  # {"message": "14px", "header": "18px"}
    weights: Dict[str, str]  # {"regular": "400", "medium": "500"}
    line_heights: Dict[str, str]


class ComponentStyle(BaseModel):
    """Style for a UI component."""
    border_radius: str
    padding: str
    shadow: Optional[str] = None
    border: Optional[str] = None
    background: Optional[str] = None


class LayoutStructure(BaseModel):
    """Layout structure of the UI."""
    type: str  # "chat-interface", "dashboard", etc.
    sections: List[str]  # ["header", "messages", "input"]
    header_height: Optional[str] = None
    footer_height: Optional[str] = None
    sidebar_width: Optional[str] = None


class DesignAnalysis(BaseModel):
    """Complete design analysis result."""
    colors: ColorPalette
    typography: TypographySettings
    layout: LayoutStructure
    components: Dict[str, ComponentStyle]
    spacing: Dict[str, str]
    effects: Dict[str, str]
    responsive_breakpoints: Optional[Dict[str, str]] = None


# Example output
example_analysis = DesignAnalysis(
    colors=ColorPalette(
        primary="#3B82F6",
        secondary="#8B5CF6",
        background="#F9FAFB",
        text_primary="#111827",
        text_secondary="#6B7280",
        border="#E5E7EB",
        user_message="#3B82F6",
        assistant_message="#FFFFFF"
    ),
    typography=TypographySettings(
        font_family="Inter, system-ui, sans-serif",
        sizes={
            "message": "14px",
            "header": "18px",
            "input": "14px",
            "small": "12px"
        },
        weights={
            "regular": "400",
            "medium": "500",
            "bold": "700"
        },
        line_heights={
            "normal": "1.5",
            "tight": "1.25",
            "loose": "1.75"
        }
    ),
    layout=LayoutStructure(
        type="chat-interface",
        sections=["header", "messages", "input"],
        header_height="60px",
        footer_height="80px"
    ),
    components={
        "chat_bubble": ComponentStyle(
            border_radius="12px",
            padding="12px 16px",
            shadow="0 1px 2px rgba(0, 0, 0, 0.1)"
        ),
        "input": ComponentStyle(
            border_radius="8px",
            padding="12px",
            border="1px solid #E5E7EB"
        ),
        "button": ComponentStyle(
            border_radius="6px",
            padding="8px 16px",
            background="#3B82F6"
        )
    },
    spacing={
        "base": "8px",
        "small": "4px",
        "medium": "16px",
        "large": "24px",
        "message_gap": "8px"
    },
    effects={
        "shadow_small": "0 1px 2px rgba(0, 0, 0, 0.05)",
        "shadow_medium": "0 4px 6px rgba(0, 0, 0, 0.1)",
        "shadow_large": "0 10px 15px rgba(0, 0, 0, 0.1)"
    },
    responsive_breakpoints={
        "mobile": "0px",
        "tablet": "768px",
        "desktop": "1024px"
    }
)
```

## Analysis Prompts for Different Design Aspects

### Color Extraction Prompt
```
Analyze the color palette in this UI:

1. Identify the primary brand color
2. Find secondary/accent colors
3. Determine background colors (main and variations)
4. Identify text colors (primary and secondary/muted)
5. Find border/divider colors
6. For chat interfaces: colors for user vs assistant messages

Provide exact hex codes. If a color appears to be a gradient, provide both colors.
```

### Layout Analysis Prompt
```
Describe the layout structure:

1. What type of interface is this? (chat, dashboard, form, etc.)
2. What are the main sections? (header, sidebar, main content, footer)
3. What are the approximate proportions/heights of each section?
4. How is content aligned? (left, center, right, justified)
5. Is there a max-width constraint?
6. What's the overall spacing/padding strategy?
```

### Component Identification Prompt
```
Identify all UI components and their styles:

1. Buttons: style, size, colors, border-radius
2. Input fields: border style, padding, height
3. Cards/containers: background, shadow, border-radius
4. Chat bubbles: shape, padding, alignment, colors
5. Headers: style, font size, colors
6. Icons: size, style, usage
7. Avatars: size, shape, placement

For each component, describe:
- Visual style (flat, raised, outlined, etc.)
- Dimensions (height, width, padding)
- Colors
- Border radius
- Shadows or other effects
```

### Typography Analysis Prompt
```
Analyze the typography:

1. Font family (identify or best guess)
2. Font sizes for:
   - Large headings
   - Medium headings
   - Body text
   - Small text (captions, labels)
3. Font weights used (light, regular, medium, bold)
4. Line heights
5. Text colors
6. Text alignment patterns
```

## Integration with ChatKit Generator

The image_analyzer output feeds directly into chatkit_generator:

```python
# Workflow
def generate_frontend_from_mockup(image_path: str, backend_url: str):
    """
    Complete workflow from image to frontend code.

    Args:
        image_path: Path to UI mockup image
        backend_url: URL of backend API

    Returns:
        Path to generated frontend directory
    """
    # Step 1: Analyze image
    design = analyze_ui_mockup(image_path)

    # Step 2: Generate ChatKit config
    from .chatkit_generator import generate_chatkit_frontend

    frontend_path = generate_chatkit_frontend(
        design_analysis=design,
        backend_url=backend_url
    )

    return frontend_path
```

## Testing Image Analysis

```python
# tests/test_image_analyzer.py
def test_analyze_simple_mockup():
    """Test analyzing a simple mockup."""
    result = analyze_ui_mockup("tests/fixtures/simple-chat.png")

    assert "colors" in result
    assert "typography" in result
    assert "layout" in result
    assert result["colors"]["primary"] is not None


def test_extract_color_palette():
    """Test color palette extraction."""
    result = analyze_ui_mockup("tests/fixtures/colorful-chat.png")
    colors = result["colors"]

    # Should have main colors
    assert colors["primary"].startswith("#")
    assert colors["background"].startswith("#")
    assert len(colors["primary"]) in [4, 7]  # #RGB or #RRGGBB
```

## Tips for Better Analysis

1. **High Quality Images**
   - Use PNG format (lossless)
   - Resolution: at least 1920x1080
   - Clear, uncompressed screenshots

2. **Multiple Views**
   - Provide desktop and mobile views separately
   - Include different states (default, hover, active)

3. **Annotations**
   - Add text annotations for specific measurements
   - Note special requirements in adjacent text

4. **Reference Designs**
   - Include style guide if available
   - Provide component library links

5. **Iterative Refinement**
   - Review generated analysis
   - Adjust and re-analyze if needed
   - Fine-tune extracted values

## Example Output

```json
{
  "colors": {
    "primary": "#3B82F6",
    "secondary": "#8B5CF6",
    "background": "#F9FAFB",
    "text_primary": "#111827",
    "text_secondary": "#6B7280",
    "border": "#E5E7EB",
    "user_message": "#3B82F6",
    "assistant_message": "#FFFFFF"
  },
  "typography": {
    "font_family": "Inter, system-ui, sans-serif",
    "sizes": {
      "heading": "24px",
      "subheading": "18px",
      "message": "14px",
      "caption": "12px"
    },
    "weights": {
      "regular": "400",
      "medium": "500",
      "semibold": "600",
      "bold": "700"
    }
  },
  "layout": {
    "type": "chat-interface",
    "sections": ["header", "messages", "input"],
    "header_height": "60px",
    "input_height": "80px",
    "max_width": "1200px"
  },
  "components": {
    "chat_bubble": {
      "border_radius": "12px",
      "padding": "12px 16px",
      "shadow": "0 1px 2px rgba(0,0,0,0.1)",
      "max_width": "70%"
    },
    "input": {
      "border_radius": "8px",
      "padding": "12px 16px",
      "border": "1px solid #E5E7EB",
      "height": "48px"
    }
  },
  "spacing": {
    "base": "8px",
    "message_gap": "12px",
    "section_padding": "24px"
  }
}
```

This structured output can be directly used to generate CSS, React components, and ChatKit configuration!
