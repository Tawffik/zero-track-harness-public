# Route 2 payout screen - 2026-12-03 ~18:35 EET

## Why this pivot is recorded (checkable later)
The OSS-AI cash path closed in 2026:
- Google OSS VRP stopped new product reports Oct 1 2026; Internet Bug Bounty paused; curl ended its bounty (https://secreport.site/blog/oss-ai-bug-bounties-2026).
- huntr shut its traditional OSS program June 30 2026 (submissions locked July 31): https://blog.huntr.com/huntr-2-0-faq and https://losec.io/blog/the-final-days-of-huntr-oss

## huntr MFV program - own words (FAQ, Jun 8 2026, https://blog.huntr.com/huntr-2-0-faq)
"The Model File Format Vulnerability program is staying put whilst we see the results of the launch. We do have plans to transition it into a challenge-based format in the future, it remains open for standard submissions at this time."
Corroborating closure quote on the live disclose form: "Open source vulnerability submissions are currently closed. Model File Format (MFV) submissions remain open" (https://huntr.com/bounties/disclose/opensource?target=https%3A%2F%2Fgithub.com%2Fwandb%2Fwandb, form text indexed by search; page itself is JS-gated to crawlers).

## Money terms (bugbountybeyond.com/ai-bug-bounty-programs/huntr, verified 2026-11-25)
- Pickle model files pay up to USD 1,500; other model formats up to USD 3,000.
- Model format track is in beta; review target 45 days.
- SecReport (2026-11-24): top criticals up to $50k, model read/write up to 10x multiplier - top end, rare. Realistic: low four figures per validated file.
- NVIDIA TensorRT joined huntr's MFV scope (huntr LinkedIn, Feb 2025). Other MFV targets seen on huntr URLs: tensorizer, avro, arm-nn flatbuffers; classes: unsafe deserialization, header-parse memory corruption (GGUF n_kv heap overflow pattern), backdoored model files.

## Vendor-own paying programs for model files
None found paying cash directly - MFV cash effectively routes through huntr. HF/PyTorch model-file bugs historically paid via huntr bounties, not vendor programs.

## Gate fit (his rules)
Research phase: local lab only (craft model files, run loaders under ASAN/AFL++ locally). No third-party logins, no personal data, no live testing of third-party targets. Submission = huntr account registration + a send - both need his explicit go per standing gates. Fits gates if held at scoping/lab until he approves.

## Lab hours verdict
YES - no claim is possible without a local fuzzing lab (AFL++, ASAN, gdb, C/C++ loader builds). This is a different discipline from our Python static reads; expected setup cost is hours-to-days before the first validated crash, and 45-day review after submission.
