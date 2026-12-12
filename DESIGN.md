# AirScript AI design system

AirScript is a local development workspace for air handwriting and OCR. Keep work surfaces quiet, align controls to a shared grid, and use compact status labels with explicit wording. Apply the near-black layering, restrained indigo and thin separators observed in the getdesign.md Linear analysis to AirScript's distinct workspace and identity.

## Tokens

| Token | Dark | Light |
| --- | --- | --- |
| Background | #0D0E12 | #F5F5F9 |
| Sidebar | #15161B | #EEEEF5 |
| Surface | #17181D | #FFFFFF |
| Elevated | #202127 | #F0F0F8 |
| Border | #292A33 | #D9D9E5 |
| Text | #F4F4F5 | #20202B |
| Secondary | #A1A1AA | #515267 |
| Muted | #9293A1 | #606177 |
| Accent action | #6155CE | #5547C3 |
| Accent text | #AAA2FF | #5444BA |
| Success | #58D99A | #137244 |
| Warning | #F4B860 | #885107 |
| Error | #FF8E9C | #A92442 |

Use local Inter Variable at 12px for metadata, 13px for controls, 14px for text, 18px for panel headings, 28px for page titles. Use Consolas or the system monospace stack for versions, endpoints and model identifiers. Use 4, 8, 12, 16, 20, 24, 32 and 40px spacing. Radius is 6px for controls and 10px for panels. Use 1px semantic borders, with shadows reserved for floating or overlay elements. Use Lucide at 16–20px with consistent stroke.

## Layout and controls

The desktop shell uses a 232px sidebar, 58px header and centered content with a 1180px maximum. Group workspace, development and preferences navigation by activity. The current route uses tinted fill and a distinct label. Collapse to a 64px rail. At 760px and below use a navigation disclosure and one-column content as space requires. Sidebar navigation stays keyboard reachable.

Use a single accent action per section. Secondary buttons use surface and hairline borders. Give inputs an explicit label and a visible focus ring. Tables use a compact header, row rules, text-aligned status labels and tabular numbers where applicable. On small screens let dense tables scroll within the panel. Dialogs use an accessible dialog primitive with focus management, a clear title and dismiss control. Tooltips supplement visible controls or named icon buttons and never carry required information.

Charts will use the semantic palette with labeled series, readable axes and a tabular alternative. Status always includes text, with an icon or dot as a secondary cue. Loading maintains layout and announces progress. Empty states name the missing content or next action. Error states describe the observable failure and provide a retry when applicable.

## Recognition workspaces

Reserve the primary column for camera preview or drawing canvas and a secondary column for recognized text and controls. Keep the preview's aspect ratio stable. Pair permission and capture feedback with text. The canvas uses a contrasting neutral work surface, undo and clear controls, and explicit capture state. Stack preview, controls and output in reading order on narrow screens. Camera, canvas and charts begin in later phases.

## Accessibility and motion

Dark is the default. Light uses the same semantic variables, and the preference persists locally. Build with semantic landmarks, a skip link, meaningful accessible names and keyboard-visible focus. Body text and controls should meet WCAG AA contrast. Reserve brief transitions for interaction feedback and remove animation under reduced motion. Keep assets local.
