# Skill: chatkit_generator

## Purpose
Generate complete ChatKit-based frontend from design analysis, creating Next.js project with custom theming and components.

## What This Skill Generates

1. **Next.js Project Structure**
2. **ChatKit Configuration**
3. **Custom Theme (CSS Variables)**
4. **React Components**
5. **API Integration**
6. **Environment Configuration**
7. **Deployment Setup**

## Generation Process

### Step 1: Project Initialization

```python
import os
from pathlib import Path
import json

def initialize_nextjs_project(project_name: str = "frontend") -> Path:
    """
    Initialize Next.js project with ChatKit dependencies.

    Args:
        project_name: Name of the frontend directory

    Returns:
        Path to created project directory
    """
    project_path = Path(project_name)
    project_path.mkdir(exist_ok=True)

    # Create package.json
    package_json = {
        "name": project_name,
        "version": "1.0.0",
        "private": True,
        "scripts": {
            "dev": "next dev",
            "build": "next build",
            "start": "next start",
            "lint": "next lint"
        },
        "dependencies": {
            "react": "^18.2.0",
            "react-dom": "^18.2.0",
            "next": "^14.0.0",
            "@openai/chatkit": "^1.0.0",  # ChatKit
            "axios": "^1.6.0"
        },
        "devDependencies": {
            "@types/node": "^20.0.0",
            "@types/react": "^18.2.0",
            "@types/react-dom": "^18.2.0",
            "typescript": "^5.0.0",
            "eslint": "^8.0.0",
            "eslint-config-next": "^14.0.0"
        }
    }

    with open(project_path / "package.json", "w") as f:
        json.dump(package_json, f, indent=2)

    return project_path
```

### Step 2: Generate ChatKit Configuration

```typescript
// frontend/lib/chatkit-config.ts
import { DesignAnalysis } from './types';

export function generateChatKitConfig(design: DesignAnalysis) {
  return `
import { ChatKitConfig } from '@openai/chatkit';

export const chatConfig: ChatKitConfig = {
  theme: {
    colors: {
      primary: '${design.colors.primary}',
      secondary: '${design.colors.secondary || design.colors.primary}',
      background: '${design.colors.background}',
      surface: '${design.colors.assistant_message || '#FFFFFF'}',
      text: {
        primary: '${design.colors.text_primary}',
        secondary: '${design.colors.text_secondary}'
      },
      border: '${design.colors.border || '#E5E7EB'}',
      userMessage: '${design.colors.user_message || design.colors.primary}',
      assistantMessage: '${design.colors.assistant_message || '#FFFFFF'}'
    },

    typography: {
      fontFamily: '${design.typography.font_family}',
      fontSize: {
        base: '${design.typography.sizes.message || '14px'}',
        sm: '${design.typography.sizes.small || '12px'}',
        lg: '${design.typography.sizes.header || '18px'}'
      },
      fontWeight: {
        normal: '${design.typography.weights.regular || '400'}',
        medium: '${design.typography.weights.medium || '500'}',
        bold: '${design.typography.weights.bold || '700'}'
      }
    },

    spacing: {
      base: '${design.spacing.base || '8px'}',
      xs: '${design.spacing.small || '4px'}',
      sm: '8px',
      md: '${design.spacing.medium || '16px'}',
      lg: '${design.spacing.large || '24px'}',
      xl: '32px'
    },

    borderRadius: {
      sm: '${design.components.button?.border_radius || '6px'}',
      md: '${design.components.chat_bubble?.border_radius || '12px'}',
      lg: '16px',
      full: '9999px'
    },

    shadows: {
      sm: '${design.effects?.shadow_small || '0 1px 2px rgba(0,0,0,0.05)'}',
      md: '${design.effects?.shadow_medium || '0 4px 6px rgba(0,0,0,0.1)'}',
      lg: '${design.effects?.shadow_large || '0 10px 15px rgba(0,0,0,0.1)'}'
    }
  },

  components: {
    message: {
      bubbleStyle: 'rounded', // or 'square', 'minimal'
      showTimestamp: true,
      showAvatar: true,
      maxWidth: '${design.components.chat_bubble?.max_width || '70%'}'
    },

    input: {
      placeholder: 'Type your message...',
      showSendButton: true,
      autoFocus: true
    },

    header: {
      title: 'Todo Assistant',
      showStatus: false
    }
  },

  behavior: {
    enableMarkdown: true,
    enableCodeHighlight: false,
    typingIndicator: true,
    scrollBehavior: 'smooth'
  }
};
`;
}
```

### Step 3: Generate CSS Variables and Theme

```css
/* frontend/styles/variables.css */
:root {
  /* Colors from design analysis */
  --color-primary: ${colors.primary};
  --color-secondary: ${colors.secondary};
  --color-background: ${colors.background};
  --color-text-primary: ${colors.text_primary};
  --color-text-secondary: ${colors.text_secondary};
  --color-border: ${colors.border};
  --color-user-message: ${colors.user_message};
  --color-assistant-message: ${colors.assistant_message};

  /* Typography */
  --font-family-base: ${typography.font_family};
  --font-size-sm: ${typography.sizes.small};
  --font-size-base: ${typography.sizes.message};
  --font-size-lg: ${typography.sizes.header};
  --font-weight-normal: ${typography.weights.regular};
  --font-weight-medium: ${typography.weights.medium};
  --font-weight-bold: ${typography.weights.bold};

  /* Spacing */
  --spacing-xs: ${spacing.small};
  --spacing-sm: ${spacing.base};
  --spacing-md: ${spacing.medium};
  --spacing-lg: ${spacing.large};

  /* Border Radius */
  --radius-sm: ${components.button.border_radius};
  --radius-md: ${components.chat_bubble.border_radius};
  --radius-lg: ${components.input.border_radius};

  /* Shadows */
  --shadow-sm: ${effects.shadow_small};
  --shadow-md: ${effects.shadow_medium};
  --shadow-lg: ${effects.shadow_large};

  /* Layout */
  --header-height: ${layout.header_height};
  --input-height: ${layout.input_height};
  --max-width: ${layout.max_width};
}
```

### Step 4: Generate Main Chat Page

```typescript
// frontend/pages/index.tsx
import { useState, useEffect } from 'react';
import { ChatWindow, ChatProvider } from '@openai/chatkit';
import { chatConfig } from '../lib/chatkit-config';
import { sendMessage } from '../lib/api';
import CustomHeader from '../components/CustomHeader';
import styles from '../styles/Chat.module.css';

export default function ChatPage() {
  const [userId] = useState('user-123'); // Replace with auth
  const [conversationId, setConversationId] = useState<number | null>(null);
  const [messages, setMessages] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(false);

  const handleSendMessage = async (message: string) => {
    setIsLoading(true);

    try {
      // Add user message immediately
      const userMessage = {
        id: Date.now().toString(),
        role: 'user',
        content: message,
        timestamp: new Date()
      };
      setMessages(prev => [...prev, userMessage]);

      // Send to backend
      const response = await sendMessage(
        userId,
        message,
        conversationId || undefined
      );

      // Update conversation ID
      if (!conversationId) {
        setConversationId(response.conversation_id);
      }

      // Add assistant message
      const assistantMessage = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: response.response,
        timestamp: new Date(),
        toolCalls: response.tool_calls
      };
      setMessages(prev => [...prev, assistantMessage]);

    } catch (error) {
      console.error('Failed to send message:', error);

      // Add error message
      const errorMessage = {
        id: (Date.now() + 1).toString(),
        role: 'assistant',
        content: 'Sorry, I encountered an error. Please try again.',
        timestamp: new Date(),
        isError: true
      };
      setMessages(prev => [...prev, errorMessage]);

    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className={styles.container}>
      <ChatProvider config={chatConfig}>
        <CustomHeader />

        <ChatWindow
          messages={messages}
          onSendMessage={handleSendMessage}
          isLoading={isLoading}
          className={styles.chatWindow}
        />
      </ChatProvider>
    </div>
  );
}
```

### Step 5: Generate API Integration

```typescript
// frontend/lib/api.ts
import axios from 'axios';

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface SendMessageRequest {
  message: string;
  conversation_id?: number;
}

export interface SendMessageResponse {
  conversation_id: number;
  response: string;
  tool_calls: Array<{
    tool: string;
    arguments: any;
    result: any;
  }>;
}

export async function sendMessage(
  userId: string,
  message: string,
  conversationId?: number
): Promise<SendMessageResponse> {
  try {
    const response = await axios.post<SendMessageResponse>(
      `${API_URL}/api/${userId}/chat`,
      {
        message,
        conversation_id: conversationId
      },
      {
        headers: {
          'Content-Type': 'application/json'
        },
        timeout: 30000 // 30 seconds
      }
    );

    return response.data;

  } catch (error) {
    if (axios.isAxiosError(error)) {
      throw new Error(
        error.response?.data?.message || 'Failed to send message'
      );
    }
    throw error;
  }
}

export async function getConversationHistory(
  userId: string,
  conversationId: number
): Promise<any[]> {
  const response = await axios.get(
    `${API_URL}/api/${userId}/conversations/${conversationId}`
  );
  return response.data.messages;
}
```

### Step 6: Generate Custom Components

```typescript
// frontend/components/CustomHeader.tsx
import styles from './CustomHeader.module.css';

interface CustomHeaderProps {
  title?: string;
  userInfo?: {
    name: string;
    avatar?: string;
  };
}

export default function CustomHeader({
  title = 'Todo Assistant',
  userInfo
}: CustomHeaderProps) {
  return (
    <header className={styles.header}>
      <div className={styles.logo}>
        <h1 className={styles.title}>{title}</h1>
      </div>

      {userInfo && (
        <div className={styles.userInfo}>
          <span className={styles.userName}>{userInfo.name}</span>
          {userInfo.avatar && (
            <img
              src={userInfo.avatar}
              alt={userInfo.name}
              className={styles.avatar}
            />
          )}
        </div>
      )}
    </header>
  );
}
```

```css
/* frontend/components/CustomHeader.module.css */
.header {
  height: var(--header-height, 60px);
  background: linear-gradient(
    135deg,
    var(--color-primary),
    var(--color-secondary)
  );
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 var(--spacing-lg, 24px);
  box-shadow: var(--shadow-sm);
}

.title {
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-bold);
  color: white;
  margin: 0;
}

.userInfo {
  display: flex;
  align-items: center;
  gap: var(--spacing-md);
}

.userName {
  color: white;
  font-size: var(--font-size-base);
}

.avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  border: 2px solid white;
}
```

### Step 7: Generate Environment Configuration

```bash
# frontend/.env.local.example
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_OPENAI_DOMAIN_KEY=your-domain-key-here
```

### Step 8: Generate Next.js Config

```javascript
// frontend/next.config.js
/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  env: {
    NEXT_PUBLIC_API_URL: process.env.NEXT_PUBLIC_API_URL,
    NEXT_PUBLIC_OPENAI_DOMAIN_KEY: process.env.NEXT_PUBLIC_OPENAI_DOMAIN_KEY
  },
  async rewrites() {
    return [
      {
        source: '/api/:path*',
        destination: `${process.env.NEXT_PUBLIC_API_URL}/api/:path*`
      }
    ];
  }
};

module.exports = nextConfig;
```

### Step 9: Generate Deployment Configuration

```json
// frontend/vercel.json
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

## Complete Generation Function

```python
def generate_chatkit_frontend(
    design_analysis: DesignAnalysis,
    backend_url: str,
    project_name: str = "frontend"
) -> Path:
    """
    Generate complete ChatKit frontend from design analysis.

    Args:
        design_analysis: Extracted design information
        backend_url: URL of backend API
        project_name: Name of frontend directory

    Returns:
        Path to generated frontend directory

    Example:
        >>> from image_analyzer import analyze_ui_mockup
        >>> design = analyze_ui_mockup("mockup.png")
        >>> frontend_path = generate_chatkit_frontend(
        ...     design,
        ...     "http://localhost:8000"
        ... )
        >>> print(f"Frontend generated at: {frontend_path}")
    """
    # Initialize project
    project_path = initialize_nextjs_project(project_name)

    # Generate files
    generate_chatkit_config(project_path, design_analysis)
    generate_css_variables(project_path, design_analysis)
    generate_main_page(project_path, design_analysis)
    generate_api_client(project_path, backend_url)
    generate_custom_components(project_path, design_analysis)
    generate_environment_files(project_path, backend_url)
    generate_nextjs_config(project_path)
    generate_deployment_config(project_path)
    generate_readme(project_path, design_analysis)

    return project_path
```

## Generated Project Structure

```
frontend/
├── package.json
├── next.config.js
├── tsconfig.json
├── vercel.json
├── .env.local.example
├── .gitignore
├── README.md
├── public/
│   └── favicon.ico
├── pages/
│   ├── _app.tsx
│   ├── _document.tsx
│   └── index.tsx
├── components/
│   ├── CustomHeader.tsx
│   ├── CustomHeader.module.css
│   ├── MessageBubble.tsx
│   └── InputArea.tsx
├── styles/
│   ├── globals.css
│   ├── variables.css
│   ├── theme.css
│   ├── Chat.module.css
│   └── components.css
├── lib/
│   ├── chatkit-config.ts
│   ├── api.ts
│   └── types.ts
└── hooks/
    └── useChat.ts
```

## Testing Generated Frontend

```bash
# Install dependencies
cd frontend
npm install

# Run development server
npm run dev

# Open in browser
open http://localhost:3000
```

## Checklist

- [ ] Package.json with all dependencies
- [ ] ChatKit configuration generated
- [ ] CSS variables match design
- [ ] Custom components created
- [ ] API integration implemented
- [ ] Environment variables configured
- [ ] Responsive design included
- [ ] Deployment config ready
- [ ] README with setup instructions
- [ ] TypeScript types defined
- [ ] Error handling implemented
- [ ] Loading states included

## Success Criteria

Generated frontend should:
- Match mockup design visually
- Be fully functional with backend
- Be responsive across devices
- Include proper error handling
- Have clear setup instructions
- Be deployment-ready
