/*
 * contact-config.js (module): the contact form's one config place.
 *
 * GATEWAY_URL is the Gateway's base URL, no path. TURNSTILE_SITE_KEY is the widget's public key
 * (its secret is the Gateway's); Cloudflare only accepts it on the widget's hostnames.
 * With GATEWAY_URL empty, sending is off: the form validates and says the message was not sent,
 * and Turnstile is never loaded.
 */
export const GATEWAY_URL = 'https://gateway.alyssonhra99.workers.dev';
export const FORM_KEY = 'pk_portfolio_LAEYLkgWxfNmgOQbevE3';
export const TURNSTILE_SITE_KEY = '0x4AAAAAAG7KDRq7of7MTPdF';
