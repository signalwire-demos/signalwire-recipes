/**
 * The recorder verify.py drives. Through a captured fetch it sends the text,
 * the card and the carousel verify.py hands it, then tries every request the
 * helpers must refuse, and prints what it captured as JSON.
 *
 * The expected values live in verify.py, which holds this output and the
 * Python surface's requests to the same one set.
 */
type Captured = { method: string; path: string; body: unknown };
const captured: Captured[] = [];
const plan = JSON.parse(process.argv[2] ?? "{}") as {
  to: string; text: string; callback: string;
  card: import("./index.js").Card; cards: import("./index.js").Card[];
};

// HttpClient captures globalThis.fetch when the client is built, so it is
// replaced before index.ts is imported
globalThis.fetch = (async (input: unknown, init?: RequestInit) => {
  const url = new URL(String(input));
  captured.push({
    method: init?.method ?? "GET",
    path: url.pathname,
    body: typeof init?.body === "string" ? JSON.parse(init.body) : null,
  });
  return new Response(JSON.stringify({ id: "msg-" + captured.length, kind: "rcs",
                                       status: "queued" }), {
    status: 201, headers: { "content-type": "application/json" },
  });
}) as typeof fetch;

const recipe = await import("./index.js");
const { reply, openUrl, card } = recipe;
// every card and action is rebuilt through the helpers, so a helper that
// refused or reshaped a valid value would show in the captured bodies
const built = (c: import("./index.js").Card) => card(c.title, {
  subtitle: c.subtitle, media: c.media,
  actions: c.actions?.map((a) =>
    a.type === "url" ? openUrl(a.title, a.url, a.webview) : reply(a.title)),
});

const returned = [
  await recipe.sendText(plan.to, plan.text),
  await recipe.sendCard(plan.to, built(plan.card), plan.callback),
  await recipe.sendCarousel(plan.to, plan.cards.map(built), [reply("Talk to a person")]),
] as Array<{ id: string }>;
// a body of exactly the maximum, counted in UTF-16 units, is sent
await recipe.sendText(plan.to, "\u{1F600}".repeat(recipe.MAX_BODY / 2));
const sent = captured.length;

// values exactly at a limit are built without complaint
let atLimits = true;
try {
  const full = card("t".repeat(recipe.MAX_TITLE),
                    { subtitle: "s".repeat(recipe.MAX_SUBTITLE) });
  recipe.carousel(Array(recipe.MAX_CARDS).fill(full),
                  Array(recipe.MAX_CAROUSEL_ACTIONS).fill(reply("x")));
  for (const view of recipe.WEBVIEWS) openUrl("Open", "https://example.com", view);
} catch {
  atLimits = false;
}

const one = card("One");
const attempts: Record<string, () => unknown> = {
  both: () => recipe.send(plan.to, { body: "hi", content: { type: "card", ...one } }),
  neither: () => recipe.send(plan.to, {}),
  longBody: () => recipe.sendText(plan.to, "\u{1F600}".repeat(recipe.MAX_BODY / 2 + 1)),
  longTitle: () => card("t".repeat(recipe.MAX_TITLE + 1)),
  longSubtitle: () => card("One", { subtitle: "s".repeat(recipe.MAX_SUBTITLE + 1) }),
  // a card built by hand is held to the same limits as one from card()
  rawLongTitle: () =>
    recipe.sendCard(plan.to, { title: "t".repeat(recipe.MAX_TITLE + 1) }),
  rawCarouselTitle: () => recipe.sendCarousel(
    plan.to, [{ title: "t".repeat(recipe.MAX_TITLE + 1) }]),
  noCards: () => recipe.sendCarousel(plan.to, []),
  tooManyCards: () =>
    recipe.sendCarousel(plan.to, Array(recipe.MAX_CARDS + 1).fill(one)),
  tooManyActions: () => recipe.sendCarousel(
    plan.to, [one], Array(recipe.MAX_CAROUSEL_ACTIONS + 1).fill(reply("x"))),
  badWebview: () => openUrl("Open", "https://example.com", "quarter"),
};
const refused: Record<string, boolean> = {};
const attemptAll = async (set: Record<string, () => unknown>) => {
  for (const [name, attempt] of Object.entries(set)) {
    try {
      await attempt();
      refused[name] = false;
    } catch {
      refused[name] = true;
    }
  }
};
await attemptAll(attempts);
// a phone number in from would send SMS, and no agent ID sends nothing
process.env["RCS_AGENT_ID"] = "+15551230199";
await attemptAll({ phoneAgent: () => recipe.sendText(plan.to, plan.text) });
delete process.env["RCS_AGENT_ID"];
await attemptAll({ noAgent: () => recipe.sendText(plan.to, plan.text) });

// printed as ASCII: a Windows console would re-encode the emoji on the way out
const ascii = (json: string) => json.replace(
  /[\u0080-\uffff]/g, (c) => "\\u" + c.charCodeAt(0).toString(16).padStart(4, "0"));
console.log(ascii(JSON.stringify({
  captured: captured.slice(0, sent), afterRefusals: captured.length - sent, refused,
  returned: returned.map((r) => r.id), atLimits,
  limits: { body: recipe.MAX_BODY, title: recipe.MAX_TITLE,
            subtitle: recipe.MAX_SUBTITLE, cards: recipe.MAX_CARDS,
            carouselActions: recipe.MAX_CAROUSEL_ACTIONS, webviews: recipe.WEBVIEWS },
})));
