# Figma links for Claude Code and Codex

Use the references that match the product and platform. Read any Figma design file the user supplies as well. Treat a Dev Mode URL as a starting point for the whole file.

## References

### eFaktura · house brand

Always review both files together for eFaktura. Use the brand guidelines for identity and the design system for components, layouts and states.

- [Web design and design system](https://www.figma.com/design/9HA1TrM9i8T1XLYSwgJEvq/Web-design---Design-system?node-id=3-247&m=dev&t=YoV8S45TQycHyJmd-1)
- [Brand guidelines](https://www.figma.com/design/mihzfZSCNYJ6Y0j7RbpyZ6/Brand-Guidelines?node-id=0-1&m=dev&t=YoV8S45TQycHyJmd-1)

### The e mark (the "mask") · all e-family products

The owner's rules (23.12.2026). They apply to every page, picture, video and animation:

- The mark is one piece. Never separate its two cards, also not in an animation.
- The mark has one flat colour. Never make a second tone, a glass card or a transparent card.
- The outline is exact. Take the path from `/Users/martinhatlas/Projects/ares/components/brand/mark-paths.ts`. Never redraw it.
- Never let an image model draw the mark. Generate the picture without it, then put the real path on top.

### Apple · iOS and iPadOS

- [Apple’s Figma profile](https://www.figma.com/@apple) — use this directory to find additional Apple resources when needed.
- [iOS and iPadOS design file](https://www.figma.com/design/ju1Pe8qtI92zWzjghW7rkQ/Untitled?node-id=0-1&m=dev&t=HOI01u7vrH17J4SR-1)

### Android

- [Android UI Kit · Community](https://www.figma.com/design/g1dH1eobyss6SmxcSxO18W/Android-UI-Kit--Community-?node-id=0-1&m=dev&t=3M4jAW63QUg4flgN-1)

## Access order

1. Use **Figma MCP first**. Check whether it can list all pages and reach their contents. A successful response for the linked node alone leaves the rest of the file unverified.
2. If MCP is unavailable, fails or gives incomplete coverage, **alert the user immediately**. Name the affected file, what failed and the fallback you will try. If the user gives no direction, continue without waiting for a reply.
3. Use **Ardia CLI** for Figma browser access. This takes precedence over general browser preferences where permitted. Read `/Users/martinhatlas/.agents/skills/ardia/SKILL.md`. Run `ardia browse script --close` and open the file URL with `withTab` in the user's signed-in Ardia session. Check the Pages panel and inspect the canvas with screenshots. Leave the user's existing tabs untouched.
   To copy a link, open **Share** in the top-right corner of Figma. Choose **Copy link** for a standard link or **Copy dev link** for a Dev Mode link.
4. If Ardia cannot access the full file, try the signed-in Figma desktop app, an already authorized Figma API connection or an available full-file export. Respect access controls. If a sign-in or permission is still needed, report the exact gap and request only the missing access.

## Review every page of each selected file

1. List all pages from the file or the Pages panel. Keep a checklist and record the total. The URL’s `node-id` identifies where to start.
2. Open **every page**. Inspect all sections, frames, components, examples and annotations, including content outside the initial viewport. Read the actual content as well as the page names. Record empty pages too.
3. For large files, work page by page in smaller sections. Expand truncated results and use visual previews alongside design data. Follow related components, variants, states, variables, styles and interaction notes needed for the task.
4. Reconcile the checklist with the page list before claiming full review. Report pages reviewed versus total for each file, the references used and any gaps. If the total is unknown or content is inaccessible, mark the review **partial** and identify what you could verify.

## Add more links

Append a Markdown link under the matching heading or add a new product or platform heading. Paste the full Dev Mode URL and note when to use it and which other files must be read with it.
