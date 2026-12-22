// node --test js/test/*.test.mjs
import test from 'node:test';
import assert from 'node:assert/strict';
import { parseNote, paperId, noteBaseUrl, slugify } from '../hackmd.js';

test('chapters, notes and papers are counted per H2', () => {
  const n = parseNote(`---
title: x
---
# Agentic RAG

[TOC]

這是**簡介**。

## Retrieval 策略
### Self-RAG
[paper](https://arxiv.org/abs/2310.11511) [pdf](https://arxiv.org/pdf/2310.11511v2.pdf)
### CRAG
https://arxiv.org/abs/2401.15884.
\`\`\`md
## not a chapter
### not a note
https://arxiv.org/abs/1111.11111
\`\`\`

Evaluation
---
- item
---
### RAGAS
arXiv:2309.15217 and [again](https://arxiv.org/abs/2310.11511)

## Retrieval 策略
# Appendix
### outside any chapter
https://doi.org/10.1016/S0140-6736(20)30183-5
`);
  assert.equal(n.intro, '這是簡介。');
  assert.deepEqual(n.chapters.map(c => [c.title, c.slug, c.notes.length, c.papers.size]), [
    ['Retrieval 策略', 'Retrieval-策略', 2, 2],
    ['Evaluation', 'Evaluation', 1, 2],
    ['Retrieval 策略', 'Retrieval-策略-1', 0, 0],
  ]);
  assert.equal(n.papers.size, 4);
  assert.ok(n.papers.has('doi:10.1016/s0140-6736(20)30183-5'));
});

test('each note keeps its own points and papers', () => {
  const [c] = parseNote(`## A
### [X](https://arxiv.org/abs/2401.00001)
- Note
    - \`Adapt\`: first
        - nested

        | a | b |
        | --- | --- |
### Empty
---
<style>.x { color: red }</style>
<a class="b" href="#top">back</a>
`).chapters;
  assert.deepEqual(c.notes.map(n => [n.title, [...n.papers.keys()], n.points]), [
    ['X', ['arxiv:2401.00001'], [{ depth: 0, text: 'Adapt: first' }, { depth: 1, text: 'nested' }]],
    ['Empty', [], []],
  ]);
  assert.ok(!/color|back/.test(c.text));
});

test('the same paper gets one id across link styles', () => {
  for (const u of ['https://arxiv.org/abs/2310.11511v1', 'https://www.arxiv.org/pdf/2310.11511.pdf',
    'https://huggingface.co/papers/2310.11511', 'https://doi.org/10.48550/arXiv.2310.11511'])
    assert.equal(paperId(u), 'arxiv:2310.11511');
  assert.equal(paperId('https://openreview.net/forum?id=abC'), 'openreview:abC');
  assert.equal(paperId('https://github.com/a/b'), null);
  assert.equal(paperId('https://huggingface.co/meta-llama'), null);
});

test('note urls are normalised', () => {
  assert.equal(noteBaseUrl('https://hackmd.io/@me/rag?view#A'), 'https://hackmd.io/@me/rag');
  assert.equal(noteBaseUrl('https://hackmd.io/AbC123/edit'), 'https://hackmd.io/AbC123');
  assert.equal(noteBaseUrl('https://hackmd.io/s/AbC'), 'https://hackmd.io/s/AbC');
  assert.equal(noteBaseUrl('https://hackmd.io/@me'), null);
  assert.equal(noteBaseUrl('https://example.com/x'), null);
});

test('slugs follow HackMD', () => {
  assert.equal(slugify('Image Upload:'), 'Image-Upload');
  assert.equal(slugify('將 CSV 渲染為表格'), '將-CSV-渲染為表格');
});
