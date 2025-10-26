# Figma MCP Server

**Purpose**: Extract designs, styles, and components from Figma Desktop for implementation

## Status
✅ **CONFIGURED** - Server added to Claude Code configuration at `http://127.0.0.1:3845/mcp`

## Prerequisites
1. **Figma Desktop App** must be running on your machine
2. **Local server** at `http://127.0.0.1:3845/mcp` must be active
3. **Restart Claude Code** to activate the MCP server

## How to Use

### Method 1: Select Frame in Figma
1. Open Figma Desktop
2. Select a frame or component in your design
3. In Claude Code, reference it naturally: "implement the selected frame"

### Method 2: Provide Figma URL
```
"Extract styles from https://figma.com/file/[FILE_ID]/[FILE_NAME]"
"Implement the login form from [figma-link]"
```

## Triggers
- Design implementation requests
- Style extraction needs: colors, typography, spacing
- Component structure analysis
- Design token extraction
- UI mockup to code conversion

## Choose Figma MCP When
- **Over manual coding**: When you have designs to implement
- **For design fidelity**: Matching exact colors, spacing, typography
- **For design systems**: Extracting reusable design tokens
- **Not for**: General UI work without Figma designs

## Works Best With
- **Magic MCP**: Figma provides design → Magic generates component
- **Context7**: Figma provides styles → Context7 provides framework patterns
- **Sequential**: Figma provides design specs → Sequential plans implementation

## Capabilities
- Extract colors, typography, spacing from designs
- Get component structure and hierarchy
- Access design tokens and variables
- Read layer properties and styles
- Export design specifications for implementation

## Examples
```
✅ "Extract the color palette from the selected artboard"
✅ "Implement this button component with exact Figma styles"
✅ "Get spacing values from the design system"
✅ "Convert this frame to React component"

❌ "Create a generic login form" (use Magic instead)
❌ "Explain CSS flexbox" (native Claude knowledge)
```

## Verification

Check if Figma MCP is connected:
```bash
claude mcp list | grep figma
```

Should show:
```
figma-desktop: http://127.0.0.1:3845/mcp (HTTP) - ✓ Connected
```

## Troubleshooting

### "Server not found" error
→ **Solution**: Restart Claude Code to load the new configuration

### "Connection failed" error
→ **Check**: Is Figma Desktop running?
→ **Check**: Can you access `http://127.0.0.1:3845/mcp` in browser?
→ **Check**: Is port 3845 not blocked by firewall?

### No resources available
→ **Check**: Have you selected a frame/component in Figma?
→ **Try**: Select different artboard and retry

## Configuration Details

**Location**: `C:\Users\2x5090\.claude.json` (project-level config)
**Transport**: HTTP
**Endpoint**: `http://127.0.0.1:3845/mcp`

## Integration Pattern for This Project

For OBS Keystroke Overlay improvements:
1. Design UI enhancements in Figma
2. Select frame in Figma Desktop
3. Use Figma MCP to extract styles
4. Apply to `overlay.html` styling
5. Test in OBS Browser Source

## Next Steps
1. **Restart Claude Code** to activate Figma MCP
2. Open Figma Desktop with your design file
3. Select a frame/component
4. Test: "What's selected in Figma?"
