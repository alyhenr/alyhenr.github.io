// Without JavaScript: the choice, the paintings, the works and the text about him are all there.
export const flow = {
  name: 'the new portfolio without JavaScript',
  context: { javaScriptEnabled: false },
  async run({ page, go, expect, shot }) {
    await go('/_novo/');
    await page.getByRole('link', { name: 'English' }).click();
    await page.waitForURL('**/en/');
    for (const t of ['Right now, I play with software.', 'We’re always learning.', 'Every planet is a project.']) await page.getByRole('heading', { name: t }).waitFor();
    for (const t of ['I’m not attached to job titles.', 'It’s in use every day.', 'The first ones are still being written.']) expect(await page.getByText(t).isVisible(), `"${t}" does not show`);
    expect(await page.getByRole('link', { name: 'See the extension' }).isVisible(), 'the extension has no link');
    expect(!(await page.locator('.abrir').isVisible()), 'a Menu button that does nothing');
    await page.locator('#obra-jarvis').scrollIntoViewIfNeeded();
    await shot('sem-js');
  },
};
