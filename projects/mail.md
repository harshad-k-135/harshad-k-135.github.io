# Mail Generator

The [Mail Generator repository](https://github.com/harshad-k-135/mail_generator) describes an automated email generation and sending system using a lightweight local language model and Gmail OAuth2.

## Engineering question

Can a local model assist with drafting while a standard authorization flow connects to an email account? The repository separates generation from Gmail integration.

<div class="diagram"><span>Prompt</span> → <span>Local language model</span> → <span>Draft</span> → <span>Gmail OAuth2</span></div>

## Constraints and verification

Generated messages need human review, and credentials should remain outside source control. No delivery rate, quality score or privacy guarantee is asserted. Consult the repository for setup, dependencies and the scope of its implementation.
