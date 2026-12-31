+++
date = '2026-10-10T14:26:00-07:00'
draft = false
title = 'AI Model Launch Timeline: OpenAI, Anthropic and Gemini'
description = 'A source-linked timeline of selected language and reasoning model launches from OpenAI, Anthropic and Google Gemini.'
tags = ['llm', 'openai', 'anthropic', 'gemini', 'timeline']
categories = ['agents']
toc = false
linenumbers = false
+++

This timeline puts selected **OpenAI, Anthropic and Google Gemini** launches side by side, starting with ChatGPT in November 2022.

Choosing a model rather than browsing history? Jump to [Which model to pick](#which-model-to-pick).

{{< model-launch-timeline >}}

## Which model replaced which

These are the family trees behind each provider's current models.

{{< model-lineage >}}

The renames that are easy to miss:

- **OpenAI:** with GPT-5.6, nano became Luna, mini became Terra, and the main GPT model became Sol. Astra arrived with GPT-6 as a new tier above Sol.
- **Google Gemini:** Gemini 4 dropped the Flash and Pro names. Flash became Hydrogen, then Helium. Argon took over Pro's place at the top (dashed, because Google doesn't name it as Pro's replacement), then Carbon replaced Argon. Neon is a new tier between Helium and Carbon.
- **Anthropic:** the names stayed the same. Fable is a new tier added above Opus.

## Which model to pick

Within each provider, from cheapest and lightest to most capable and expensive:

- **Anthropic:** Haiku < Sonnet < Opus < Fable
- **OpenAI:** Luna < Terra < Sol < Astra
- **Google Gemini:** Flash-Lite < Helium < Neon < Carbon

{{< model-ladder >}}

To remember them:

- **Anthropic** names grow with the size of the work: a haiku is three lines, a sonnet is fourteen, an opus is a major work. Fable is the exception to memorize: it sits above Opus.
- **OpenAI** names move outward and get bigger: Moon, Earth, Sun, stars.
- **Gemini** element names don't follow the periodic table. Remember that Carbon is the top and Helium is the everyday model, with Neon between them.

This table lines up comparable models. Prices are US dollars per million input/output tokens, as of December 30, 2026.

| Use it for | Anthropic | OpenAI | Google Gemini |
| --- | --- | --- | --- |
| **High volume:** classification, extraction, routing | Haiku 5.5<br>$0.10/<wbr>$0.50 | GPT-6 Luna<br>$0.10/<wbr>$0.50 | 3.5 Flash-Lite<br>$0.30/<wbr>$2.50 |
| **Everyday:** bug fixes, well-scoped coding, data analysis, drafting | Sonnet 5.6<br>$2/<wbr>$10 | GPT-6.1 Terra<br>$1/<wbr>$5<br>GPT-6.2 Sol<br>$2/<wbr>$10 | Helium<br>$1.50/<wbr>$7.50 |
| **Complex:** large refactors, long-running coding agents | Opus 5.6<br>$4/<wbr>$20 | No direct match; try Sol, then Astra | 4 Neon<br>$3/<wbr>$15<br>4 Carbon<br>$4/<wbr>$20 |
| **Hardest:** deep research, agent sessions that run for hours | Fable 5.2<br>$8/<wbr>$40 | GPT-6.3 Astra<br>$8/<wbr>$40 | No direct match; use Carbon |

A simple way to choose: start in the row that matches the task, move down a row if the results fall short, and move up a row if they are good enough to try something cheaper.

Some cost details to watch:

- From Sonnet to Opus to Fable, each step doubles the price. From Haiku to Sonnet, it is 20 times.
- Long prompts can cost more. Haiku 5.5 is five times the price above 100,000 input tokens. The OpenAI models charge twice the input price and 1.5 times the output price above 272,000.
- Price per token is not price per task. A stronger model that finishes in fewer attempts can be cheaper overall.

Current pricing: [Claude](https://platform.claude.com/docs/en/about-claude/pricing), [OpenAI](https://developers.openai.com/api/docs/pricing), [Gemini](https://aistudio.google.com/docs/pricing).

## Release logs

For more details, see the providers' release logs:

- [OpenAI API changelog](https://developers.openai.com/api/docs/changelog)
- [Claude release notes](https://platform.claude.com/docs/en/release-notes/overview)
- [Gemini API changelog](https://ai.google.dev/gemini-api/docs/changelog)
