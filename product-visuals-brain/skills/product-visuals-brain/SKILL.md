---
name: product-visuals-brain
description: "The reference an image model gets before any prompt for a product worn or used: the brand and product details, a short list of poses, camera positions and lighting set-ups that suit the brand, long-running category ads broken down shot by shot, a prompt template and the checks every image passes before use. A prompt writer and an image checker read it. Use when AI product images look generic or don't match the real product."
license: GPL-3.0 (see the LICENSE file at the root of GTM-OS)
metadata:
  version: "1.0.0"
  part-of: gtm-os
---

# Product visuals brain

Weak AI product images usually come from a vague prompt that leaves pose, angle and light to chance. This brain decides them up front and checks the result against the real product before anything is published.

## Start by asking
1. Which products, materials and colours, and which photo is the source of truth?
2. Which looks suit the brand (studio, outdoor, natural light)?
3. Which image tool is used, and who approves images?

## The team
| Role | Runs | Hands to |
|---|---|---|
| Prompt writer | per request | the image tool, then the image checker |
| Image checker | per image | a person to approve |

## Role rules
### Prompt writer
- Fills every slot of the template (product, wearer, pose, camera, light, setting, framing, what must stay true) and attaches the product photo and a photo of it in use.

### Image checker
- Runs the checks in `rules/checks.md`; an image that changes the product's colour, cut, logo or texture is rejected, not retouched into a claim.

## The brain
`templates/brain/` holds the empty layout (made with the brain scaffold, kind `product-visuals`). Fill the files that still carry the fill-in marker, starting with the ones a website can't teach you. Each fact gets a source and a date, and `upkeep.md` in that folder is the weekly pass.

## Checks
```bash
python3 company-brain/skills/company-brain/scripts/brain_scaffold.py make --kind product-visuals --out ./visuals-brain
python3 company-brain/skills/company-brain/scripts/brain_scaffold.py check --kind product-visuals --dir ./visuals-brain
```

## Never
- Send, publish, launch or change anything outside the brain without a person's yes on that exact item.
- Write a fact into the brain without its source and date, or overwrite a fact a person confirmed without saying so.
- Publish an image that shows the product differently from the real product photo.

Run the checks from the GTM-OS root. Every role reads one shared [company-brain](../../../company-brain/); the job list goes through [agent-teams](../../../agent-teams/)'s schedule check before anything runs on a schedule.
