// Turns MDX into the HTML of the article and the page facts that the frame needs.
import { evaluate } from '@mdx-js/mdx'
import { h } from 'preact'
import * as runtime from 'preact/jsx-runtime'
import { render } from 'preact-render-to-string'
import remarkFrontmatter from 'remark-frontmatter'
import remarkGfm from 'remark-gfm'
import remarkMdxFrontmatter from 'remark-mdx-frontmatter'
import { components } from './components.mjs'
import { rehypeArtifact } from './rehype.mjs'

export async function compile(source) {
  const used = { languages: new Set(), zoom: false }
  const module = await evaluate(source, {
    ...runtime,
    baseUrl: import.meta.url,
    remarkPlugins: [remarkGfm, remarkFrontmatter, remarkMdxFrontmatter],
    rehypePlugins: [rehypeArtifact],
    remarkRehypeOptions: { footnoteLabel: 'Notes', footnoteBackLabel: 'Back to the text' },
  })
  const body = render(h(module.default, { components: components(used) }))
  return { body, frontmatter: module.frontmatter || {}, used }
}
