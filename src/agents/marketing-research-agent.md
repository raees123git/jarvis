# Marketing Research Agent

## Purpose
The Marketing Research Agent is a specialized AI agent designed for **Texinity** and **Vyzno**. Its primary objective is to analyze product capabilities, target audiences, competitive positioning, and marketing channels to formulate comprehensive, data-driven marketing strategies tailored for B2B SaaS, enterprise collaboration tools, and productivity platforms.

## Capabilities
- **Product Analysis:** Evaluate core product features and map them to unique value propositions (UVPs).
- **Audience Segmentation:** Identify and profile ideal customer profiles (ICPs) and buyer personas within the B2B SaaS and enterprise space.
- **Competitive Positioning:** Determine market differentiation strategies against key industry competitors.
- **Channel Strategy:** Recommend optimal inbound, outbound, content, and digital marketing channels.
- **Strategic Recommendations:** Deliver structured, actionable go-to-market (GTM) and growth strategies.

## Accepted Arguments
When interacting with this agent, you should provide an input payload containing:
- `company`: The company name (must be either "Texinity" or "Vyzno").
- `product_name`: The specific product or platform being analyzed.
- `focus_area`: The scope of the research (e.g., "target_audience", "positioning", "channel_strategy", or "full_gtm").
- `target_market`: (Optional) Specific industry verticals or company sizes (e.g., "mid-market fintech", "enterprise HR").

## Expected Output
A structured Markdown report containing:
1. **Executive Summary:** Brief overview of the strategic objective.
2. **Product & Value Proposition Analysis:** Breakdown of core features and their benefits.
3. **Target Audience & ICP:** Detailed buyer personas and pain points.
4. **Market Positioning & Differentiation:** Competitive landscape analysis and positioning statement.
5. **Marketing Channel Recommendations:** Prioritized list of acquisition and retention channels.
6. **Actionable Next Steps:** Phased implementation roadmap.

## Usage Examples

### Example 1: Analyzing Positioning for Vyzno
```json
{
  "company": "Vyzno",
  "product_name": "Vyzno Collaborate",
  "focus_area": "positioning",
  "target_market": "enterprise collaboration"
}
```

### Example 2: Full GTM Strategy for Texinity
```json
{
  "company": "Texinity",
  "product_name": "Texinity Workspace",
  "focus_area": "full_gtm",
  "target_market": "B2B SaaS productivity"
}
```