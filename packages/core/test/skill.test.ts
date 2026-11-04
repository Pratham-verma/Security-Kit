import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
// @ts-expect-error -- plain JS build script
import { generate } from '../scripts/build-skill.mjs';
import { loadDefaultKnowledgeBase } from '../src/index.js';

const skill = (p: string) => fileURLToPath(new URL(`../../../plugins/securitykit/skills/securitykit/${p}`, import.meta.url));

describe('/securitykit Claude skill', () => {
  it('ships control references that match the knowledge base (run `npm run build:skill`)', () => {
    const files = generate() as Record<string, string>;
    expect(readdirSync(skill('references/controls')).sort()).toEqual(Object.keys(files).sort());
    for (const [name, text] of Object.entries(files)) expect(readFileSync(skill(`references/controls/${name}`), 'utf8'), name).toBe(text);
  });

  it('covers every control in the knowledge base', () => {
    const all = Object.values(generate() as Record<string, string>).join('\n');
    for (const c of loadDefaultKnowledgeBase().components.values()) {
      for (const x of c.controls) expect(all, x.id).toContain(`### ${x.id} — `);
    }
  });

  it('only points at reference files and control IDs that exist', () => {
    const body = readFileSync(skill('SKILL.md'), 'utf8') + readFileSync(skill('references/scopes.md'), 'utf8') + readFileSync(skill('references/deep-review.md'), 'utf8');
    for (const [, ref] of body.matchAll(/`(references\/[\w/-]+\.md)`/g)) expect(existsSync(skill(ref!)), ref).toBe(true);
    const ids = new Set([...loadDefaultKnowledgeBase().components.values()].flatMap((c) => c.controls.map((x) => x.id)));
    for (const [id] of body.matchAll(/\b[A-Z]+-C\d+\b/g)) expect(ids.has(id), id).toBe(true);
  });
});
