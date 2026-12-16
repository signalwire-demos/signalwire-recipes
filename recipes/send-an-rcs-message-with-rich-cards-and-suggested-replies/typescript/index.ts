/**
 * Send an RCS message with rich cards and suggested replies.
 *
 * RCS goes out on the endpoint that sends SMS: POST /api/messaging/messages.
 * The `from` field picks the channel. A phone number sends SMS; the ID of an
 * RCS agent sends RCS. Plain text rides in `body`. A card, a carousel or text
 * with suggestions rides in `content`, and a request carries one of the two,
 * never both.
 *
 * @signalwire/sdk 2.0.5 has no wrapper for this path, so the request goes
 * through the HTTP client the namespaces share.
 *
 *     npm start text +15551230100 "Your order has shipped."
 *     npm start card +15551230100
 *     npm start carousel +15551230100
 */
import "dotenv/config";
import { pathToFileURL } from "node:url";
import { RestClient } from "@signalwire/sdk";

// reads SIGNALWIRE_PROJECT_ID / SIGNALWIRE_API_TOKEN / SIGNALWIRE_SPACE
export const client = new RestClient();
const http = (client.calling as unknown as {
  _http: { post(path: string, body: unknown): Promise<unknown> };
})._http;

// The spec's limits. Past them the platform answers 422, so the helpers refuse
// the value before any request is made. A string's length in JavaScript
// already counts a character outside the Basic Multilingual Plane as two,
// which is how the spec counts.
export const MAX_BODY = 3072;
export const MAX_TITLE = 200;
export const MAX_SUBTITLE = 2000;
export const MAX_CARDS = 10;
export const MAX_CAROUSEL_ACTIONS = 3;
export const WEBVIEWS = ["browser", "full", "half", "tall"] as const;

export type Webview = (typeof WEBVIEWS)[number];
export type Action =
  | { type: "reply"; title: string }
  | { type: "url"; title: string; url: string; webview?: Webview };
export interface Card {
  title: string;
  subtitle?: string;
  media?: string;
  actions?: Action[];
}
// The five content types the spec defines. The helpers below build the card
// and the carousel; the other three can be passed to send() as written.
export type Content =
  | ({ type: "card" } & Card)
  | { type: "carousel"; cards: Card[]; actions?: Action[] }
  | { type: "suggestions"; text: string; actions: Action[] }
  | { type: "media"; url: string }
  | { type: "location"; title: string; latitude: number; longitude: number;
      label?: string };

/**
 * The agent's ID from its page in the Dashboard. It is a UUID, not a phone
 * number, and it is what makes the message RCS.
 */
function agentId(): string {
  const agent = process.env["RCS_AGENT_ID"] ?? "";
  if (!agent) throw new Error("RCS_AGENT_ID is not set");
  // a phone number here would send SMS, so anything but a UUID is refused
  if (!/^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i.test(agent)) {
    throw new Error("RCS_AGENT_ID must be the agent's UUID, not a phone number");
  }
  return agent;
}

/** A suggested reply. A tap comes back to the agent as an inbound message. */
export function reply(title: string): Action {
  return { type: "reply", title };
}

/**
 * A button that opens a URL: in the browser, or in a webview inside the
 * messaging app at full, half or tall height.
 */
export function openUrl(title: string, url: string, webview?: string): Action {
  if (webview === undefined) return { type: "url", title, url };
  if (!(WEBVIEWS as readonly string[]).includes(webview)) {
    throw new Error(`webview must be one of ${WEBVIEWS.join(", ")}`);
  }
  return { type: "url", title, url, webview: webview as Webview };
}

/** The spec's limits on a card, held however the card was built. */
function checked(one: Card): Card {
  if (one.title.length > MAX_TITLE) {
    throw new Error(`a card title is at most ${MAX_TITLE} characters`);
  }
  if ((one.subtitle ?? "").length > MAX_SUBTITLE) {
    throw new Error(`a card subtitle is at most ${MAX_SUBTITLE} characters`);
  }
  return one;
}

/** One rich card: a title, with an optional subtitle, image and buttons. */
export function card(title: string, rest: Omit<Card, "title"> = {}): Card {
  const out: Card = { title };
  if (rest.subtitle) out.subtitle = rest.subtitle;
  if (rest.media) out.media = rest.media;
  if (rest.actions?.length) out.actions = rest.actions;
  return checked(out);
}

/**
 * A row of cards the recipient scrolls sideways, with up to three suggestions
 * under it.
 */
export function carousel(cards: Card[], actions?: Action[]): Content {
  if (cards.length < 1 || cards.length > MAX_CARDS) {
    throw new Error(`a carousel holds 1 to ${MAX_CARDS} cards`);
  }
  cards.forEach(checked);
  if (!actions?.length) return { type: "carousel", cards };
  if (actions.length > MAX_CAROUSEL_ACTIONS) {
    throw new Error(`a carousel takes at most ${MAX_CAROUSEL_ACTIONS} suggestions`);
  }
  return { type: "carousel", cards, actions };
}

export interface Outgoing {
  body?: string;
  content?: Content;
  status_callback?: string;
}

/** Send one RCS message from the agent: `body` or `content`, not both. */
export async function send(to: string, message: Outgoing): Promise<unknown> {
  const { body, content, status_callback } = message;
  if ((body === undefined) === (content === undefined)) {
    throw new Error(
      "send body for plain text or content for rich content, one of the two");
  }
  const out: Record<string, unknown> = { to, from: agentId() };
  if (body !== undefined) {
    if (body.length > MAX_BODY) {
      throw new Error(`an RCS body is at most ${MAX_BODY} characters`);
    }
    out["body"] = body;
  } else {
    out["content"] = content;
  }
  if (status_callback) out["status_callback"] = status_callback;
  return http.post("/api/messaging/messages", out);
}

export function sendText(to: string, body: string, status_callback?: string) {
  return send(to, { body, status_callback });
}

/** A single card is the card's own fields beside `type: card`. */
export function sendCard(to: string, one: Card, status_callback?: string) {
  return send(to, { content: { type: "card", ...checked(one) }, status_callback });
}

export function sendCarousel(to: string, cards: Card[], actions?: Action[],
                             status_callback?: string) {
  return send(to, { content: carousel(cards, actions), status_callback });
}

export const SHIPPED = card("Your order has shipped", {
  subtitle: "Arriving Thursday",
  media: "https://example.com/box.png",
  actions: [reply("Track it"),
            openUrl("View order", "https://example.com/orders/1042", "half")],
});

// compared as URLs, so a checkout path with a space in it still matches
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const [kind, to, text] = process.argv.slice(2);
  let out: unknown;
  if (kind === "text" && to) {
    out = await sendText(to, text ?? "Your order has shipped.");
  } else if (kind === "card" && to) {
    out = await sendCard(to, SHIPPED);
  } else if (kind === "carousel" && to) {
    const returns = card("Start a return", { actions: [reply("Return an item")] });
    out = await sendCarousel(to, [SHIPPED, returns], [reply("Talk to a person")]);
  } else {
    console.error("usage: npm start text|card|carousel <to> [body]");
    process.exit(2);
  }
  console.log(JSON.stringify(out, null, 2));
}
