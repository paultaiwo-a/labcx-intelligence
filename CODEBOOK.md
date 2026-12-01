# Text Coding Codebook — Vireo Lab Supply

Use one primary theme per comment. Prefer the theme that best matches the customer’s main complaint or praise. If none fit, use **Other** and set `ambiguous = true`.

## Themes

### Response time
**Covers:** waiting for a reply, slow follow-up, long resolution, missed SLA.  
**Include:** “still waiting”, “took days”, “no update”.  
**Exclude:** product defects with no wait-time complaint.  
**Examples:** “Waited three days for any reply.” / “Resolution took longer than promised.”

### Communication
**Covers:** unclear updates, no follow-up, tone, conflicting messages.  
**Include:** “never called back”, “dismissive”, “confusing status”.  
**Exclude:** purely technical wrong answers (use Technical expertise).  
**Examples:** “Status updates were unclear.” / “Tone of the reply felt dismissive.”

### Technical expertise
**Covers:** wrong answer, escalations, issue not fixed, agent knowledge gaps.  
**Include:** “had to escalate”, “didn’t know the product”.  
**Exclude:** confirmed software bugs (use Product or software defect).  
**Examples:** “Answer did not fix the calibration error.” / “Escalated twice for a correct solution.”

### Product or software defect
**Covers:** errors, bugs, broken features, instrument faults.  
**Include:** crash, error code, firmware bug, broken feature.  
**Exclude:** shipping of the wrong item (use Ordering and delivery).  
**Examples:** “Software crashes when exporting results.” / “Firmware bug after the update.”

### Account, access and billing
**Covers:** login, permissions, invoices, charges, refunds.  
**Include:** password, permissions, invoice, refund.  
**Exclude:** website search/navigation with no account issue.  
**Examples:** “Cannot reset portal password.” / “Invoice charged the wrong rate.”

### Website and information
**Covers:** finding products, documentation, navigation, search.  
**Include:** docs missing, broken links, hard to find, search.  
**Exclude:** checkout or shipment problems (use Ordering and delivery).  
**Examples:** “Cannot find product documentation.” / “Search results don’t match the catalog.”

### Ordering and delivery
**Covers:** quotes, checkout, stock, shipping, incomplete orders.  
**Include:** backorder, late shipment, wrong item, quote delay.  
**Exclude:** invoice/refund disputes (use Account, access and billing).  
**Examples:** “Backorder on critical consumables.” / “Shipment arrived incomplete.”

### Other
Anything that fits none of the above. Mark `ambiguous = true`. A high Other rate means the codebook needs a new theme.
