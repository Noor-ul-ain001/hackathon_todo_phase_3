# UI Agent - Detailed Specification

## Overview
The UI Agent is a specialized agent that analyzes UI mockup images and generates complete ChatKit-based frontend implementations.

---

## Core Skills

### 1. image_analyzer
**Purpose**: Analyze UI mockup images to extract design elements

**Inputs**:
- Image file (PNG, JPG, PDF, or path to Figma export)
- Analysis focus (layout, colors, components, typography)

**Process**:
1. Use vision model to examine the image
2. Identify major layout sections:
   - Header/navigation area
   - Main chat message area
   - Message input section
   - Sidebar (if present)
3. Extract color palette:
   - Primary colors
   - Secondary colors
   - Background colors
   - Text colors
   - Accent colors
4. Identify typography:
   - Font families (estimate or specify)
   - Font sizes
   - Font weights
   - Line heights
5. Detect component patterns:
   - Chat bubble styles
   - Button designs
   - Input field styling
   - Avatar styles
   - Icons

**Outputs**:
```json
{
  "layout": {
    "type": "chat-interface",
    "sections": ["header", "messages", "input"],
    "header_height": "60px",
    "input_height": "80px"
  },
  "colors": {
    "primary": "#3B82F6",
    "secondary": "#8B5CF6",
    "background": "#F9FAFB",
    "message_user": "#3B82F6",
    "message_assistant": "#FFFFFF",
    "text_primary": "#111827",
    "text_secondary": "#6B7280"
  },
  "typography": {
    "font_family": "Inter, system-ui, sans-serif",
    "sizes": {
      "message": "14px",
      "header": "18px",
      "input": "14px"
    }
  },
  "components": {
    "chat_bubble": {
      "border_radius": "12px",
      "padding": "12px 16px",
      "shadow": "0 1px 2px rgba(0,0,0,0.1)"
    },
    "input": {
      "border": "1px solid #E5E7EB",
      "border_radius": "8px",
      "padding": "12px"
    }
  }
}
```

---

### 2. chatkit_generator
**Purpose**: Generate OpenAI ChatKit configuration and setup files

**Inputs**:
- Design analysis JSON (from image_analyzer)
- Project name
- Backend API URL

**Process**:
1. Generate ChatKit theme configuration
2. Create custom CSS overrides
3. Set up Next.js/React project structure
4. Configure ChatKit provider
5. Add custom styling

**Outputs**:
- `frontend/package.json` - Dependencies
- `frontend/chatkit.config.js` - ChatKit configuration
- `frontend/styles/theme.css` - Custom theme
- `frontend/pages/_app.js` - App configuration
- `frontend/pages/index.js` - Main chat page
- `frontend/.env.local` - Environment variables
- `frontend/README.md` - Setup instructions

---

### 3. component_builder
**Purpose**: Create custom React components based on design analysis

**Inputs**:
- Component specifications from design analysis
- Component type (header, message, input, sidebar)

**Process**:
1. Identify components not covered by default ChatKit
2. Generate React component code
3. Add proper TypeScript types
4. Include responsive styles
5. Add interaction handlers

**Outputs**:
Example components:
- `frontend/components/CustomHeader.tsx`
- `frontend/components/MessageBubble.tsx`
- `frontend/components/InputArea.tsx`
- `frontend/components/UserAvatar.tsx`

---

### 4. style_extractor
**Purpose**: Extract and generate comprehensive styling system

**Inputs**:
- Design analysis
- UI mockup image

**Process**:
1. Create CSS custom properties (variables)
2. Generate utility classes
3. Create component-specific styles
4. Add responsive breakpoints
5. Include dark mode support (if detected in mockup)

**Outputs**:
```css
/* frontend/styles/variables.css */
:root {
  --color-primary: #3B82F6;
  --color-secondary: #8B5CF6;
  --color-background: #F9FAFB;
  --color-message-user: #3B82F6;
  --color-message-assistant: #FFFFFF;

  --font-family-base: Inter, system-ui, sans-serif;
  --font-size-message: 14px;
  --font-size-header: 18px;

  --border-radius-bubble: 12px;
  --border-radius-input: 8px;

  --spacing-small: 8px;
  --spacing-medium: 16px;
  --spacing-large: 24px;
}
```

---

## UI Agent Workflow

### Step 1: Image Reception
```
User provides: "Here's my chat UI mockup: [image]"
```

### Step 2: Skill Activation Sequence
1. **image_analyzer** → Extract all design elements
2. **style_extractor** → Create styling system
3. **chatkit_generator** → Generate ChatKit setup
4. **component_builder** → Create custom components

### Step 3: File Generation
Generate complete frontend codebase:
```
frontend/
├── package.json
├── next.config.js
├── chatkit.config.js
├── .env.local.example
├── pages/
│   ├── _app.tsx
│   ├── _document.tsx
│   └── index.tsx
├── components/
│   ├── CustomHeader.tsx
│   ├── MessageBubble.tsx
│   ├── InputArea.tsx
│   └── UserAvatar.tsx
├── styles/
│   ├── variables.css
│   ├── theme.css
│   ├── components.css
│   └── responsive.css
├── lib/
│   ├── api.ts (backend integration)
│   └── types.ts
└── README.md
```

### Step 4: Validation
- Ensure all components are responsive
- Verify color contrast accessibility
- Check ChatKit integration
- Validate environment configuration

---

## Example Interaction

### User Input
```
"Analyze this chat interface mockup and create the frontend:
[Attaches image of modern chat UI with:
- Dark header with gradient
- White message bubbles for assistant (left-aligned)
- Blue message bubbles for user (right-aligned)
- Modern input field with send button
- Avatar icons for each message]"
```

### UI Agent Process

1. **image_analyzer executes**:
   - Identifies header with dark gradient (#1E293B to #334155)
   - Detects message bubble styles
   - Extracts color scheme
   - Identifies avatar placement
   - Measures spacing and padding

2. **style_extractor generates**:
   - CSS variables for all colors
   - Custom properties for spacing
   - Responsive breakpoints
   - Animation definitions

3. **chatkit_generator creates**:
   - Next.js project structure
   - ChatKit provider setup
   - API integration code
   - Environment configuration

4. **component_builder produces**:
   - Custom header with gradient
   - Styled message bubbles
   - Input area with send button
   - Avatar components

### UI Agent Output
```
✓ Generated frontend codebase at: frontend/
✓ Created 12 files
✓ ChatKit configured with custom theme
✓ Components match mockup design
✓ Responsive design included
✓ API integration ready

Next steps:
1. cd frontend
2. npm install
3. Configure .env.local with:
   - NEXT_PUBLIC_API_URL=http://localhost:8000
   - NEXT_PUBLIC_OPENAI_DOMAIN_KEY=your-key
4. npm run dev

Note: Add your deployment domain to OpenAI allowlist:
https://platform.openai.com/settings/organization/security/domain-allowlist
```

---

## Advanced Features

### Responsive Design Detection
If the mockup shows mobile and desktop views:
1. Detect different layouts
2. Generate appropriate breakpoints
3. Create media queries
4. Ensure fluid transitions

### Animation Detection
If the mockup indicates animations:
1. Identify animated elements
2. Generate CSS animations or Framer Motion code
3. Add smooth transitions
4. Ensure performance

### Accessibility
Automatically include:
- ARIA labels
- Keyboard navigation
- Focus states
- Color contrast validation
- Screen reader support

---

## Error Handling

### Image Quality Issues
If image is unclear:
1. Request higher resolution
2. Ask for specific clarifications
3. Provide assumptions and confirm

### Ambiguous Designs
If design elements are ambiguous:
1. Generate multiple variations
2. Ask user to choose preferred approach
3. Document assumptions in code comments

### Missing Information
If critical info is missing:
1. Use sensible defaults
2. Document what was assumed
3. Provide easy customization options

---

## Integration with Other Agents

### Dependencies
- Requires backend API URL from **API Backend Agent**
- Uses environment configuration from **Deployment Agent**

### Outputs Used By
- **Testing Agent**: Generates frontend tests
- **Documentation Agent**: Documents UI components
- **Deployment Agent**: Deploys frontend to Vercel

---

## Testing the Generated UI

The UI Agent should also generate:
1. Component tests (Jest + React Testing Library)
2. Visual regression tests (if applicable)
3. Accessibility tests
4. API integration tests

Example test file:
```typescript
// frontend/__tests__/MessageBubble.test.tsx
import { render, screen } from '@testing-library/react';
import MessageBubble from '../components/MessageBubble';

test('renders user message with correct styling', () => {
  render(<MessageBubble role="user" content="Hello" />);
  const bubble = screen.getByText('Hello');
  expect(bubble).toHaveStyle({ backgroundColor: 'var(--color-message-user)' });
});
```

---

## Performance Considerations

### Image Optimization
- Generate optimized image imports
- Use Next.js Image component
- Add lazy loading

### Code Splitting
- Split components appropriately
- Use dynamic imports for heavy components
- Optimize bundle size

### CSS Optimization
- Use CSS modules or CSS-in-JS efficiently
- Minimize CSS file sizes
- Remove unused styles

---

## Deployment Configuration

The UI Agent generates deployment-ready configs:

### Vercel
```json
{
  "buildCommand": "npm run build",
  "outputDirectory": ".next",
  "devCommand": "npm run dev",
  "installCommand": "npm install",
  "framework": "nextjs",
  "env": {
    "NEXT_PUBLIC_API_URL": "@api_url",
    "NEXT_PUBLIC_OPENAI_DOMAIN_KEY": "@openai_domain_key"
  }
}
```

### GitHub Pages (if static export)
```javascript
// next.config.js
module.exports = {
  output: 'export',
  images: { unoptimized: true },
  basePath: '/todo-chatbot'
};
```

---

## Example Generated Code

### ChatKit Configuration
```javascript
// frontend/chatkit.config.js
export const chatKitConfig = {
  theme: {
    colors: {
      primary: '#3B82F6',
      secondary: '#8B5CF6',
      background: '#F9FAFB',
      userMessage: '#3B82F6',
      assistantMessage: '#FFFFFF',
      text: '#111827',
      textSecondary: '#6B7280'
    },
    fonts: {
      base: 'Inter, system-ui, sans-serif',
      sizes: {
        message: '14px',
        header: '18px',
        input: '14px'
      }
    },
    spacing: {
      messagePadding: '12px 16px',
      containerPadding: '24px'
    },
    borderRadius: {
      message: '12px',
      input: '8px'
    }
  },
  components: {
    Message: {
      styles: {
        userBubble: 'user-message-bubble',
        assistantBubble: 'assistant-message-bubble'
      }
    }
  }
};
```

### Main Chat Page
```typescript
// frontend/pages/index.tsx
import { useState, useEffect } from 'react';
import { ChatProvider, ChatWindow } from '@openai/chatkit';
import CustomHeader from '../components/CustomHeader';
import { chatKitConfig } from '../chatkit.config';

export default function Home() {
  const [userId] = useState('user-123'); // Get from auth

  const handleSendMessage = async (message: string) => {
    const response = await fetch(
      `${process.env.NEXT_PUBLIC_API_URL}/api/${userId}/chat`,
      {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message })
      }
    );

    const data = await response.json();
    return data.response;
  };

  return (
    <ChatProvider config={chatKitConfig}>
      <div className="chat-container">
        <CustomHeader />
        <ChatWindow
          onSendMessage={handleSendMessage}
          placeholder="Ask me to manage your tasks..."
        />
      </div>
    </ChatProvider>
  );
}
```

---

## Success Metrics

The UI Agent is successful when:
- Generated UI matches mockup >90% similarity
- All components are functional
- Responsive design works on mobile/tablet/desktop
- ChatKit integrates correctly
- Code is production-ready
- Deployment configuration is complete
- Documentation is clear

---

## Future Enhancements

1. **Multi-page Support**: Generate multiple page designs
2. **Component Library**: Build reusable component library
3. **Theme Variants**: Generate light/dark modes automatically
4. **Localization**: Add i18n support
5. **Animation Library**: Advanced animation generation
