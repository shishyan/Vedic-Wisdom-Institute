// Redirect diagram JPG/PNG/WEBP preview images to Cloudflare R2 (`media.gurukuladesam.org`)
// while passing PDF/drawio document downloads through untouched.
export async function onRequest(context) {
  const url = new URL(context.request.url);
  if (/\.(?:jpe?g|png|webp)$/i.test(url.pathname)) {
    return Response.redirect(`https://media.gurukuladesam.org${url.pathname}${url.search}`, 301);
  }
  return context.next();
}
