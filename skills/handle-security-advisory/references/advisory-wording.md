<!-- SPDX-FileCopyrightText: 2026 LibreCode coop and contributors
     SPDX-License-Identifier: AGPL-3.0-or-later -->

# Security advisory wording

Use this model to write or rewrite the text of a public advisory. The facts still come from the [disclosure preflight](disclosure-checklist.md); this file only covers how to tell them.

An advisory is read by an administrator who needs to act, and often by someone who is meeting the project for the first time. Tell the problem plainly, and let the good impression come from care: a fix that is ready, clear guidance, gratitude and an open door.

## Sections

1. **Summary:** what happened and the versions that fix it, in the same paragraph. When there is no fixed release yet, say so.
2. **Who is affected:** the configurations that are affected, those that are not, what someone could do, what they needed for it, and what the problem does not allow.
3. **What to do:** a table with the affected and first fixed versions of each line, the steps needed after the update, and what to do until then.
4. **What we changed:** the correction in user terms and one concrete measure that keeps the problem from coming back, such as an automated test.
5. **Severity:** the CVSS score and vector and the CWE, without comment.
6. **Thank you:** the reporters by name.
7. **Take part and get help:** how to report privately, how to contribute, and one line about professional support when the project offers it.

## Tone

- Write short sentences in plain words, for someone who does not know the code. Explain a technical term where it first appears.
- Never use "only", "just" or "unlikely" to make the problem look smaller. A limit goes in when it is a verified fact, stated without adjectives.
- Describe the impact, but not the exact action that triggers it. The same goes for commit titles and release notes written before the disclosure.
- When an earlier fix was incomplete or an earlier advisory was wrong, say it openly, apologize and tell readers what to do now.
- State the source of the version ranges, for example that they come from reading the source code of each release.
- Keep the invitation and the support line in the last section. The description of the problem never carries promotion.
- Replace contract-like paragraphs about old versions with one simple sentence.
- Name a reporter only after they accept the credit. Until then, keep the name in the draft and list the pending acceptance as an open point.

## After publication

- Once the fixed versions are available and publication is approved, do not hold the advisory back to give people time to update. The public fix already shows the problem to anyone who looks for it.
- The project usually has no way to contact its users directly, so do not promise or assume it. Add one line with a link to the advisory in the places it already has, such as the notes of the fixed release and an existing community channel: who needs to update and to which version. Each edit or message needs its own approval.

## Template

Replace every placeholder with verified facts and official links of the target project. Remove what does not apply.

```markdown
## Summary

<What happened, in one or two sentences.> This is fixed in <product> <fixed versions>, available in <distribution channel>.

## Who is affected

<Affected configurations. If a setting was always off, say that it is not affected.>

<What someone could do and what they needed for it.> This problem does not allow anyone to <verified limit>.

## What to do

Update <product> to the fixed version for your <platform>:

| <Platform> | Affected versions | Fixed in |
| --- | --- | --- |
| <supported line> | <first> to <last> | <first fixed version> |
| <end-of-life line> | <first> to <last> | Update <platform>, then <product> |

<How the affected versions were identified.>

<Steps needed after the update, if any.>

If you cannot update today, <mitigation>. <What the mitigation does not cover.>

## What we changed

<The correction in user terms.> We added automated tests to keep this from coming back.

## Severity

<Level>, CVSS v3.1 <score> (<vector>), <CWE>.

## Thank you

Thank you to @<reporter>, who reported this privately and gave us time to fix it.

## Take part and get help

<One sentence about the project and its community.> Security fixes for supported versions are free for everyone.

- Found something that worries you? Report it privately: <link to the security policy>. You are welcome even if you are not sure it is a security problem.
- Want to help with code, tests, translations or documentation? Start with our contributing guide: <link>.
- Need help with an update, or still on an older version? <Organization> offers professional support: <verified contact>.
```
