# Sealed Chatbot

## What does it do?

It makes your life harder.

This is a local AI chatbot that gets a real answer from a local LLM, then scrambles the answer before showing it to you. If you want the original answer back, you need the correct key and the decode tool.

So the machine still knows the answer. It just refuses to hand it over cleanly.

## How it works

The system takes a normal answer from a local model running through **Ollama** (current setup uses **Gemma 3n**, but the brain can be swapped for other local LLMs too), then applies two reversible transformations:

- **word-order shuffle** using a Josephus-Fibonacci process
- **letter shuffle** using a keyed affine permutation

That produces a sealed message plus a public stamp.

Later, the original message can be restored with:
- the correct key
- the stamp
- the decode tool

## Core idea

plain answer → scramble → sealed output  
sealed output + key + stamp → restore original answer

## Files

- `main.py` — chat loop
- `brain.py` — local model connection
- `brain_fake.py` — old fallback/testing brain
- `session.py` — key, seal state, message index
- `word_shuffle.py` — word-order algorithm
- `letter_shuffle.py` — letter-level algorithm
- `codec.py` — combines both algorithms
- `editor.py` — decode tool

## Run

```bash
python main.py


#( `zendaya` is the safeword used to switch the chatbot between sealed mode and plain mode.)

