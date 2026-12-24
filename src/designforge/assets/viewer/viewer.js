/* DesignForge viewer (DF-DEC-007): one component that shows a book's or document's inner parts in the browser.
 *
 * Modes: slides (an image each, thumbnails, speaker notes), cards (flashcards to flip, with a
 * pile to repeat) and quiz (multiple choice, a score and the sections to reread).
 *
 * Markup: <div class="site-viewer" data-viewer-src="viewer.json"></div>, or the manifest inline in a
 * <script type="application/json"> child. The manifest follows schemas/viewer.schema.json. Every
 * value from the manifest is set as text or as an attribute, never parsed as markup.
 * Section preview: when the manifest carries `sections`, "Read 6.2.2" and a References link with a
 * `section` open that section's text in a panel beside the stage, with a link to the book; every
 * other link opens in a new tab, so a viewer inside an iframe never loads a page into the frame.
 * Progress: when the manifest names a `store`, the learned cards and the quiz answers are kept in the
 * browser (localStorage key "designforge.viewer:" + store), keyed by each item's text, so they survive
 * a reload; "Reset progress" forgets them. Nothing leaves the browser.
 * Icons: Bootstrap Icons 1.13.1 (MIT), see NOTICE.md.
 */
(() => {
  "use strict";
  const ICONS = {
    "prev": "<path fill-rule=\"evenodd\" d=\"M11.354 1.646a.5.5 0 0 1 0 .708L5.707 8l5.647 5.646a.5.5 0 0 1-.708.708l-6-6a.5.5 0 0 1 0-.708l6-6a.5.5 0 0 1 .708 0\"/>",
    "next": "<path fill-rule=\"evenodd\" d=\"M4.646 1.646a.5.5 0 0 1 .708 0l6 6a.5.5 0 0 1 0 .708l-6 6a.5.5 0 0 1-.708-.708L10.293 8 4.646 2.354a.5.5 0 0 1 0-.708\"/>",
    "notes": "<path d=\"M14.5 3a.5.5 0 0 1 .5.5v9a.5.5 0 0 1-.5.5h-13a.5.5 0 0 1-.5-.5v-9a.5.5 0 0 1 .5-.5zm-13-1A1.5 1.5 0 0 0 0 3.5v9A1.5 1.5 0 0 0 1.5 14h13a1.5 1.5 0 0 0 1.5-1.5v-9A1.5 1.5 0 0 0 14.5 2z\"/><path d=\"M3 5.5a.5.5 0 0 1 .5-.5h9a.5.5 0 0 1 0 1h-9a.5.5 0 0 1-.5-.5M3 8a.5.5 0 0 1 .5-.5h9a.5.5 0 0 1 0 1h-9A.5.5 0 0 1 3 8m0 2.5a.5.5 0 0 1 .5-.5h6a.5.5 0 0 1 0 1h-6a.5.5 0 0 1-.5-.5\"/>",
    "full": "<path fill-rule=\"evenodd\" d=\"M5.828 10.172a.5.5 0 0 0-.707 0l-4.096 4.096V11.5a.5.5 0 0 0-1 0v3.975a.5.5 0 0 0 .5.5H4.5a.5.5 0 0 0 0-1H1.732l4.096-4.096a.5.5 0 0 0 0-.707m4.344 0a.5.5 0 0 1 .707 0l4.096 4.096V11.5a.5.5 0 1 1 1 0v3.975a.5.5 0 0 1-.5.5H11.5a.5.5 0 0 1 0-1h2.768l-4.096-4.096a.5.5 0 0 1 0-.707m0-4.344a.5.5 0 0 0 .707 0l4.096-4.096V4.5a.5.5 0 1 0 1 0V.525a.5.5 0 0 0-.5-.5H11.5a.5.5 0 0 0 0 1h2.768l-4.096 4.096a.5.5 0 0 0 0 .707m-4.344 0a.5.5 0 0 1-.707 0L1.025 1.732V4.5a.5.5 0 0 1-1 0V.525a.5.5 0 0 1 .5-.5H4.5a.5.5 0 0 1 0 1H1.732l4.096 4.096a.5.5 0 0 1 0 .707\"/>",
    "exit": "<path d=\"M5.5 0a.5.5 0 0 1 .5.5v4A1.5 1.5 0 0 1 4.5 6h-4a.5.5 0 0 1 0-1h4a.5.5 0 0 0 .5-.5v-4a.5.5 0 0 1 .5-.5m5 0a.5.5 0 0 1 .5.5v4a.5.5 0 0 0 .5.5h4a.5.5 0 0 1 0 1h-4A1.5 1.5 0 0 1 10 4.5v-4a.5.5 0 0 1 .5-.5M0 10.5a.5.5 0 0 1 .5-.5h4A1.5 1.5 0 0 1 6 11.5v4a.5.5 0 0 1-1 0v-4a.5.5 0 0 0-.5-.5h-4a.5.5 0 0 1-.5-.5m10 1a1.5 1.5 0 0 1 1.5-1.5h4a.5.5 0 0 1 0 1h-4a.5.5 0 0 0-.5.5v4a.5.5 0 0 1-1 0z\"/>",
    "pptx": "<path fill-rule=\"evenodd\" d=\"M14 4.5V11h-1V4.5h-2A1.5 1.5 0 0 1 9.5 3V1H4a1 1 0 0 0-1 1v9H2V2a2 2 0 0 1 2-2h5.5zM1.5 11.85h1.6q.434 0 .732.179.302.175.46.477t.158.677-.16.677q-.159.299-.464.474a1.45 1.45 0 0 1-.732.173H2.29v1.342H1.5zm2.06 1.714a.8.8 0 0 0 .085-.381q0-.34-.185-.521-.185-.182-.513-.182h-.659v1.406h.66a.8.8 0 0 0 .374-.082.57.57 0 0 0 .238-.24m1.302-1.714h1.6q.434 0 .732.179.302.175.46.477t.158.677-.16.677q-.158.299-.464.474a1.45 1.45 0 0 1-.732.173h-.803v1.342h-.79zm2.06 1.714a.8.8 0 0 0 .085-.381q0-.34-.185-.521-.184-.182-.513-.182H5.65v1.406h.66a.8.8 0 0 0 .374-.082.57.57 0 0 0 .238-.24m2.852 2.285v-3.337h1.137v-.662H7.846v.662H8.98v3.337zm3.796-3.999h.893l-1.274 2.007 1.254 1.992h-.908l-.85-1.415h-.035l-.853 1.415h-.861l1.24-2.016-1.228-1.983h.931l.832 1.439h.035z\"/>",
    "pdf": "<path fill-rule=\"evenodd\" d=\"M14 4.5V14a2 2 0 0 1-2 2h-1v-1h1a1 1 0 0 0 1-1V4.5h-2A1.5 1.5 0 0 1 9.5 3V1H4a1 1 0 0 0-1 1v9H2V2a2 2 0 0 1 2-2h5.5zM1.6 11.85H0v3.999h.791v-1.342h.803q.43 0 .732-.173.305-.175.463-.474a1.4 1.4 0 0 0 .161-.677q0-.375-.158-.677a1.2 1.2 0 0 0-.46-.477q-.3-.18-.732-.179m.545 1.333a.8.8 0 0 1-.085.38.57.57 0 0 1-.238.241.8.8 0 0 1-.375.082H.788V12.48h.66q.327 0 .512.181.185.183.185.522m1.217-1.333v3.999h1.46q.602 0 .998-.237a1.45 1.45 0 0 0 .595-.689q.196-.45.196-1.084 0-.63-.196-1.075a1.43 1.43 0 0 0-.589-.68q-.396-.234-1.005-.234zm.791.645h.563q.371 0 .609.152a.9.9 0 0 1 .354.454q.118.302.118.753a2.3 2.3 0 0 1-.068.592 1.1 1.1 0 0 1-.196.422.8.8 0 0 1-.334.252 1.3 1.3 0 0 1-.483.082h-.563zm3.743 1.763v1.591h-.79V11.85h2.548v.653H7.896v1.117h1.606v.638z\"/>",
    "flip": "<path d=\"M11.534 7h3.932a.25.25 0 0 1 .192.41l-1.966 2.36a.25.25 0 0 1-.384 0l-1.966-2.36a.25.25 0 0 1 .192-.41m-11 2h3.932a.25.25 0 0 0 .192-.41L2.692 6.23a.25.25 0 0 0-.384 0L.342 8.59A.25.25 0 0 0 .534 9\"/><path fill-rule=\"evenodd\" d=\"M8 3c-1.552 0-2.94.707-3.857 1.818a.5.5 0 1 1-.771-.636A6.002 6.002 0 0 1 13.917 7H12.9A5 5 0 0 0 8 3M3.1 9a5.002 5.002 0 0 0 8.757 2.182.5.5 0 1 1 .771.636A6.002 6.002 0 0 1 2.083 9z\"/>",
    "know": "<path d=\"M12.736 3.97a.733.733 0 0 1 1.047 0c.286.289.29.756.01 1.05L7.88 12.01a.733.733 0 0 1-1.065.02L3.217 8.384a.757.757 0 0 1 0-1.06.733.733 0 0 1 1.047 0l3.052 3.093 5.4-6.425z\"/>",
    "again": "<path fill-rule=\"evenodd\" d=\"M8 3a5 5 0 1 1-4.546 2.914.5.5 0 0 0-.908-.417A6 6 0 1 0 8 2z\"/><path d=\"M8 4.466V.534a.25.25 0 0 0-.41-.192L5.23 2.308a.25.25 0 0 0 0 .384l2.36 1.966A.25.25 0 0 0 8 4.466\"/>",
    "shuffle": "<path fill-rule=\"evenodd\" d=\"M0 3.5A.5.5 0 0 1 .5 3H1c2.202 0 3.827 1.24 4.874 2.418.49.552.865 1.102 1.126 1.532.26-.43.636-.98 1.126-1.532C9.173 4.24 10.798 3 13 3v1c-1.798 0-3.173 1.01-4.126 2.082A9.6 9.6 0 0 0 7.556 8a9.6 9.6 0 0 0 1.317 1.918C9.828 10.99 11.204 12 13 12v1c-2.202 0-3.827-1.24-4.874-2.418A10.6 10.6 0 0 1 7 9.05c-.26.43-.636.98-1.126 1.532C4.827 11.76 3.202 13 1 13H.5a.5.5 0 0 1 0-1H1c1.798 0 3.173-1.01 4.126-2.082A9.6 9.6 0 0 0 6.444 8a9.6 9.6 0 0 0-1.317-1.918C4.172 5.01 2.796 4 1 4H.5a.5.5 0 0 1-.5-.5\"/><path d=\"M13 5.466V1.534a.25.25 0 0 1 .41-.192l2.36 1.966c.12.1.12.284 0 .384l-2.36 1.966a.25.25 0 0 1-.41-.192m0 9v-3.932a.25.25 0 0 1 .41-.192l2.36 1.966c.12.1.12.284 0 .384l-2.36 1.966a.25.25 0 0 1-.41-.192\"/>",
    "open": "<path fill-rule=\"evenodd\" d=\"M8.636 3.5a.5.5 0 0 0-.5-.5H1.5A1.5 1.5 0 0 0 0 4.5v10A1.5 1.5 0 0 0 1.5 16h10a1.5 1.5 0 0 0 1.5-1.5V7.864a.5.5 0 0 0-1 0V14.5a.5.5 0 0 1-.5.5h-10a.5.5 0 0 1-.5-.5v-10a.5.5 0 0 1 .5-.5h6.636a.5.5 0 0 0 .5-.5\"/><path fill-rule=\"evenodd\" d=\"M16 .5a.5.5 0 0 0-.5-.5h-5a.5.5 0 0 0 0 1h3.793L6.146 9.146a.5.5 0 1 0 .708.708L15 1.707V5.5a.5.5 0 0 0 1 0z\"/>",
    "trophy": "<path d=\"M2.5.5A.5.5 0 0 1 3 0h10a.5.5 0 0 1 .5.5q0 .807-.034 1.536a3 3 0 1 1-1.133 5.89c-.79 1.865-1.878 2.777-2.833 3.011v2.173l1.425.356c.194.048.377.135.537.255L13.3 15.1a.5.5 0 0 1-.3.9H3a.5.5 0 0 1-.3-.9l1.838-1.379c.16-.12.343-.207.537-.255L6.5 13.11v-2.173c-.955-.234-2.043-1.146-2.833-3.012a3 3 0 1 1-1.132-5.89A33 33 0 0 1 2.5.5m.099 2.54a2 2 0 0 0 .72 3.935c-.333-1.05-.588-2.346-.72-3.935m10.083 3.935a2 2 0 0 0 .72-3.935c-.133 1.59-.388 2.885-.72 3.935M3.504 1q.01.775.056 1.469c.13 2.028.457 3.546.87 4.667C5.294 9.48 6.484 10 7 10a.5.5 0 0 1 .5.5v2.61a1 1 0 0 1-.757.97l-1.426.356a.5.5 0 0 0-.179.085L4.5 15h7l-.638-.479a.5.5 0 0 0-.18-.085l-1.425-.356a1 1 0 0 1-.757-.97V10.5A.5.5 0 0 1 9 10c.516 0 1.706-.52 2.57-2.864.413-1.12.74-2.64.87-4.667q.045-.694.056-1.469z\"/>",
    "close": "<path d=\"M2.146 2.854a.5.5 0 1 1 .708-.708L8 7.293l5.146-5.147a.5.5 0 0 1 .708.708L8.707 8l5.147 5.146a.5.5 0 0 1-.708.708L8 8.707l-5.146 5.147a.5.5 0 0 1-.708-.708L7.293 8z\"/>",
    "refs": "<path d=\"M2 4a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v11.5a.5.5 0 0 1-.777.416L7 13.101l-4.223 2.815A.5.5 0 0 1 2 15.5zm2-1a1 1 0 0 0-1 1v10.566l3.723-2.482a.5.5 0 0 1 .554 0L11 14.566V4a1 1 0 0 0-1-1z\"/><path d=\"M4.268 1H12a1 1 0 0 1 1 1v11.768l.223.148A.5.5 0 0 0 14 13.5V2a2 2 0 0 0-2-2H6a2 2 0 0 0-1.732 1\"/>",
    "book": "<path d=\"M1 2.828c.885-.37 2.154-.769 3.388-.893 1.33-.134 2.458.063 3.112.752v9.746c-.935-.53-2.12-.603-3.213-.493-1.18.12-2.37.461-3.287.811zm7.5-.141c.654-.689 1.782-.886 3.112-.752 1.234.124 2.503.523 3.388.893v9.923c-.918-.35-2.107-.692-3.287-.81-1.094-.111-2.278-.039-3.213.492zM8 1.783C7.015.936 5.587.81 4.287.94c-1.514.153-3.042.672-3.994 1.105A.5.5 0 0 0 0 2.5v11a.5.5 0 0 0 .707.455c.882-.4 2.303-.881 3.68-1.02 1.409-.142 2.59.087 3.223.877a.5.5 0 0 0 .78 0c.633-.79 1.814-1.019 3.222-.877 1.378.139 2.8.62 3.681 1.02A.5.5 0 0 0 16 13.5v-11a.5.5 0 0 0-.293-.455c-.952-.433-2.48-.952-3.994-1.105C10.413.809 8.985.936 8 1.783\"/>",
    "download": "<path d=\"M.5 9.9a.5.5 0 0 1 .5.5v2.5a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-2.5a.5.5 0 0 1 1 0v2.5a2 2 0 0 1-2 2H2a2 2 0 0 1-2-2v-2.5a.5.5 0 0 1 .5-.5\"/><path d=\"M7.646 11.854a.5.5 0 0 0 .708 0l3-3a.5.5 0 0 0-.708-.708L8.5 10.293V1.5a.5.5 0 0 0-1 0v8.793L5.354 8.146a.5.5 0 1 0-.708.708z\"/>",
    "zoomIn": "<path fill-rule=\"evenodd\" d=\"M6.5 12a5.5 5.5 0 1 0 0-11 5.5 5.5 0 0 0 0 11M13 6.5a6.5 6.5 0 1 1-13 0 6.5 6.5 0 0 1 13 0\"/>  <path d=\"M10.344 11.742q.044.06.098.115l3.85 3.85a1 1 0 0 0 1.415-1.414l-3.85-3.85a1 1 0 0 0-.115-.1 6.5 6.5 0 0 1-1.398 1.4z\"/>  <path fill-rule=\"evenodd\" d=\"M6.5 3a.5.5 0 0 1 .5.5V6h2.5a.5.5 0 0 1 0 1H7v2.5a.5.5 0 0 1-1 0V7H3.5a.5.5 0 0 1 0-1H6V3.5a.5.5 0 0 1 .5-.5\"/>",
    "zoomOut": "<path fill-rule=\"evenodd\" d=\"M6.5 12a5.5 5.5 0 1 0 0-11 5.5 5.5 0 0 0 0 11M13 6.5a6.5 6.5 0 1 1-13 0 6.5 6.5 0 0 1 13 0\"/>  <path d=\"M10.344 11.742q.044.06.098.115l3.85 3.85a1 1 0 0 0 1.415-1.414l-3.85-3.85a1 1 0 0 0-.115-.1 6.5 6.5 0 0 1-1.398 1.4z\"/>  <path fill-rule=\"evenodd\" d=\"M3 6.5a.5.5 0 0 1 .5-.5h6a.5.5 0 0 1 0 1h-6a.5.5 0 0 1-.5-.5\"/>",
    "fit": "<path d=\"M0 3.5A1.5 1.5 0 0 1 1.5 2h13A1.5 1.5 0 0 1 16 3.5v9a1.5 1.5 0 0 1-1.5 1.5h-13A1.5 1.5 0 0 1 0 12.5zM1.5 3a.5.5 0 0 0-.5.5v9a.5.5 0 0 0 .5.5h13a.5.5 0 0 0 .5-.5v-9a.5.5 0 0 0-.5-.5z\"/>  <path d=\"M2 4.5a.5.5 0 0 1 .5-.5h3a.5.5 0 0 1 0 1H3v2.5a.5.5 0 0 1-1 0zm12 7a.5.5 0 0 1-.5.5h-3a.5.5 0 0 1 0-1H13V8.5a.5.5 0 0 1 1 0z\"/>",
    "branches": "<path fill-rule=\"evenodd\" d=\"M6 3.5A1.5 1.5 0 0 1 7.5 2h1A1.5 1.5 0 0 1 10 3.5v1A1.5 1.5 0 0 1 8.5 6v1H11a.5.5 0 0 1 .5.5v1a.5.5 0 0 1-1 0V8h-5v.5a.5.5 0 0 1-1 0v-1A.5.5 0 0 1 5 7h2.5V6A1.5 1.5 0 0 1 6 4.5zM8.5 5a.5.5 0 0 0 .5-.5v-1a.5.5 0 0 0-.5-.5h-1a.5.5 0 0 0-.5.5v1a.5.5 0 0 0 .5.5zM3 11.5A1.5 1.5 0 0 1 4.5 10h1A1.5 1.5 0 0 1 7 11.5v1A1.5 1.5 0 0 1 5.5 14h-1A1.5 1.5 0 0 1 3 12.5zm1.5-.5a.5.5 0 0 0-.5.5v1a.5.5 0 0 0 .5.5h1a.5.5 0 0 0 .5-.5v-1a.5.5 0 0 0-.5-.5zm4.5.5a1.5 1.5 0 0 1 1.5-1.5h1a1.5 1.5 0 0 1 1.5 1.5v1a1.5 1.5 0 0 1-1.5 1.5h-1A1.5 1.5 0 0 1 9 12.5zm1.5-.5a.5.5 0 0 0-.5.5v1a.5.5 0 0 0 .5.5h1a.5.5 0 0 0 .5-.5v-1a.5.5 0 0 0-.5-.5z\"/>",
    "search": "<path d=\"M11.742 10.344a6.5 6.5 0 1 0-1.397 1.398h-.001q.044.06.098.115l3.85 3.85a1 1 0 0 0 1.415-1.414l-3.85-3.85a1 1 0 0 0-.115-.1zM12 6.5a5.5 5.5 0 1 1-11 0 5.5 5.5 0 0 1 11 0\"/>",
    "csv": "<path fill-rule=\"evenodd\" d=\"M14 4.5V14a2 2 0 0 1-2 2h-1v-1h1a1 1 0 0 0 1-1V4.5h-2A1.5 1.5 0 0 1 9.5 3V1H4a1 1 0 0 0-1 1v9H2V2a2 2 0 0 1 2-2h5.5zM3.517 14.841a1.13 1.13 0 0 0 .401.823q.195.162.478.252.284.091.665.091.507 0 .859-.158.354-.158.539-.44.187-.284.187-.656 0-.336-.134-.56a1 1 0 0 0-.375-.357 2 2 0 0 0-.566-.21l-.621-.144a1 1 0 0 1-.404-.176.37.37 0 0 1-.144-.299q0-.234.185-.384.188-.152.512-.152.214 0 .37.068a.6.6 0 0 1 .246.181.56.56 0 0 1 .12.258h.75a1.1 1.1 0 0 0-.2-.566 1.2 1.2 0 0 0-.5-.41 1.8 1.8 0 0 0-.78-.152q-.439 0-.776.15-.337.149-.527.421-.19.273-.19.639 0 .302.122.524.124.223.352.367.228.143.539.213l.618.144q.31.073.463.193a.39.39 0 0 1 .152.326.5.5 0 0 1-.085.29.56.56 0 0 1-.255.193q-.167.07-.413.07-.175 0-.32-.04a.8.8 0 0 1-.248-.115.58.58 0 0 1-.255-.384zM.806 13.693q0-.373.102-.633a.87.87 0 0 1 .302-.399.8.8 0 0 1 .475-.137q.225 0 .398.097a.7.7 0 0 1 .272.26.85.85 0 0 1 .12.381h.765v-.072a1.33 1.33 0 0 0-.466-.964 1.4 1.4 0 0 0-.489-.272 1.8 1.8 0 0 0-.606-.097q-.534 0-.911.223-.375.222-.572.632-.195.41-.196.979v.498q0 .568.193.976.197.407.572.626.375.217.914.217.439 0 .785-.164t.55-.454a1.27 1.27 0 0 0 .226-.674v-.076h-.764a.8.8 0 0 1-.118.363.7.7 0 0 1-.272.25.9.9 0 0 1-.401.087.85.85 0 0 1-.478-.132.83.83 0 0 1-.299-.392 1.7 1.7 0 0 1-.102-.627zm8.239 2.238h-.953l-1.338-3.999h.917l.896 3.138h.038l.888-3.138h.879z\"/>",
    "svg": "<path fill-rule=\"evenodd\" d=\"M14 4.5V14a2 2 0 0 1-2 2v-1a1 1 0 0 0 1-1V4.5h-2A1.5 1.5 0 0 1 9.5 3V1H4a1 1 0 0 0-1 1v9H2V2a2 2 0 0 1 2-2h5.5zM0 14.841a1.13 1.13 0 0 0 .401.823q.194.162.478.252.285.091.665.091.507 0 .858-.158.355-.158.54-.44a1.17 1.17 0 0 0 .187-.656q0-.336-.135-.56a1 1 0 0 0-.375-.357 2 2 0 0 0-.565-.21l-.621-.144a1 1 0 0 1-.405-.176.37.37 0 0 1-.143-.299q0-.234.184-.384.187-.152.513-.152.214 0 .37.068a.6.6 0 0 1 .245.181.56.56 0 0 1 .12.258h.75a1.1 1.1 0 0 0-.199-.566 1.2 1.2 0 0 0-.5-.41 1.8 1.8 0 0 0-.78-.152q-.44 0-.776.15-.337.149-.528.421-.19.273-.19.639 0 .302.123.524t.351.367q.229.143.54.213l.618.144q.31.073.462.193a.39.39 0 0 1 .153.326.5.5 0 0 1-.085.29.56.56 0 0 1-.256.193q-.167.07-.413.07-.176 0-.32-.04a.8.8 0 0 1-.248-.115.58.58 0 0 1-.255-.384zm4.575 1.09h.952l1.327-3.999h-.879l-.887 3.138H5.05l-.897-3.138h-.917zm5.483-3.293q.114.228.14.492h-.776a.8.8 0 0 0-.096-.249.7.7 0 0 0-.17-.19.7.7 0 0 0-.237-.126 1 1 0 0 0-.3-.044q-.427 0-.664.302-.235.3-.235.85v.497q0 .352.097.616a.9.9 0 0 0 .305.413.87.87 0 0 0 .518.146 1 1 0 0 0 .457-.097.67.67 0 0 0 .273-.263q.09-.164.09-.364v-.254h-.823v-.59h1.576v.798q0 .29-.096.55a1.3 1.3 0 0 1-.293.457 1.4 1.4 0 0 1-.495.314q-.296.111-.698.111a2 2 0 0 1-.752-.132 1.45 1.45 0 0 1-.534-.377 1.6 1.6 0 0 1-.319-.58 2.5 2.5 0 0 1-.105-.745v-.507q0-.54.199-.949.202-.406.583-.633.383-.228.926-.228.357 0 .635.1.282.1.48.275.2.176.314.407\"/>",
    "md": "<path fill-rule=\"evenodd\" d=\"M14 4.5V14a2 2 0 0 1-2 2H9v-1h3a1 1 0 0 0 1-1V4.5h-2A1.5 1.5 0 0 1 9.5 3V1H4a1 1 0 0 0-1 1v9H2V2a2 2 0 0 1 2-2h5.5zM.706 13.189v2.66H0V11.85h.806l1.14 2.596h.026l1.14-2.596h.8v3.999h-.716v-2.66h-.038l-.946 2.159h-.516l-.952-2.16H.706Zm3.919 2.66V11.85h1.459q.609 0 1.005.234t.589.68q.195.445.196 1.075 0 .634-.196 1.084-.197.451-.595.689-.396.237-1 .237H4.626Zm1.353-3.354h-.562v2.707h.562q.279 0 .484-.082a.8.8 0 0 0 .334-.252 1.1 1.1 0 0 0 .196-.422q.067-.252.067-.592a2.1 2.1 0 0 0-.117-.753.9.9 0 0 0-.354-.454q-.238-.152-.61-.152\"/>",
    "txt": "<path fill-rule=\"evenodd\" d=\"M14 4.5V14a2 2 0 0 1-2 2h-2v-1h2a1 1 0 0 0 1-1V4.5h-2A1.5 1.5 0 0 1 9.5 3V1H4a1 1 0 0 0-1 1v9H2V2a2 2 0 0 1 2-2h5.5zM1.928 15.849v-3.337h1.136v-.662H0v.662h1.134v3.337zm4.689-3.999h-.894L4.9 13.289h-.035l-.832-1.439h-.932l1.228 1.983-1.24 2.016h.862l.853-1.415h.035l.85 1.415h.907l-1.253-1.992zm1.93.662v3.337h-.794v-3.337H6.619v-.662h3.064v.662H8.546Z\"/>"
  };
  const LABELS = {
    en: {
      prev: "Previous", next: "Next", notes: "Speaker notes", full: "Full screen", exit: "Exit full screen",
      slide: "Slide", thumbs: "Slides", noNotes: "No notes for this slide.", download: "Download",
      failed: "The viewer could not load this document.",
      card: "Card", cards: "Flashcards", flip: "Flip the card", again: "Show it again later", know: "I know it",
      shuffle: "Shuffle", learned: "learned", front: "Front", back: "Back", flipHint: "Select the card or press Space to flip it.",
      question: "Question", quiz: "Quiz", score: "Score", right: "Right.", wrong: "Not quite. The answer is",
      read: "Read", result: "Result", scored: "You answered {right} of {total} right.", reread: "Sections to reread",
      allRight: "Every answer right: nothing to reread.", again2: "Start again", unanswered: "Answer every question to see the result.",
      refs: "References", close: "Close", inSection: "In this section", openBook: "Open in the book",
      edition: "Edition", preview: "Section preview", reset: "Reset progress",
      due: "{n} due today", missed: "Review the ones I missed",
      step: "Step", tour: "Guided tour", seen: "seen", tourDone: "Every step seen", steps: "Steps"
    },
    es: {
      prev: "Anterior", next: "Siguiente", notes: "Notas del orador", full: "Pantalla completa", exit: "Salir de pantalla completa",
      slide: "Diapositiva", thumbs: "Diapositivas", noNotes: "Esta diapositiva no tiene notas.", download: "Descargar",
      failed: "El visor no pudo cargar este documento.",
      card: "Tarjeta", cards: "Tarjetas", flip: "Dar la vuelta", again: "Repetir más tarde", know: "Me la sé",
      shuffle: "Barajar", learned: "aprendidas", front: "Anverso", back: "Reverso", flipHint: "Pulsa la tarjeta o la barra espaciadora para darle la vuelta.",
      question: "Pregunta", quiz: "Cuestionario", score: "Puntuación", right: "Correcto.", wrong: "No exactamente. La respuesta es",
      read: "Leer", result: "Resultado", scored: "Has acertado {right} de {total}.", reread: "Secciones para releer",
      allRight: "Todas correctas: nada que releer.", again2: "Empezar de nuevo", unanswered: "Responde todas las preguntas para ver el resultado.",
      refs: "Referencias", close: "Cerrar", inSection: "En esta sección", openBook: "Abrir en el libro",
      edition: "Edición", preview: "Vista previa de la sección", reset: "Borrar el progreso",
      due: "{n} para hoy", missed: "Repasar las que fallé",
      step: "Paso", tour: "Recorrido guiado", seen: "vistos", tourDone: "Todos los pasos vistos", steps: "Pasos"
    },
  };
  const MODES = new Set(["slides", "cards", "quiz", "tour"]);
  const LETTERS = "ABCDEF";
  const reduced = () => window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function icon(name, size) {
    const s = size || 20;
    return '<svg aria-hidden="true" focusable="false" width="' + s + '" height="' + s + '" viewBox="0 0 16 16" fill="currentColor">' + (ICONS[name] || "") + "</svg>";
  }

  // Progress kept in this browser for a manifest with a `store` name; null when there is none or
  // storage is unavailable. Items are keyed by their own text, so a new edition keeps what still applies.
  const STORE = "designforge.viewer:";
  function memory(data) {
    if (typeof data.store !== "string" || !data.store) return null;
    const key = STORE + data.store;
    try {
      window.localStorage.getItem(key);
    } catch (error) {
      return null;
    }
    return {
      read() {
        try {
          const value = JSON.parse(window.localStorage.getItem(key) || "{}");
          return value && typeof value === "object" && !Array.isArray(value) ? value : {};
        } catch (error) {
          return {};
        }
      },
      write(value) {
        try {
          window.localStorage.setItem(key, JSON.stringify(value));
        } catch (error) {
          /* Storage is full or refused: the progress stays in this page only. */
        }
      },
      clear() {
        try {
          window.localStorage.removeItem(key);
        } catch (error) {
          /* Nothing to forget. */
        }
      }
    };
  }
  function itemKey(item) {
    return String(item.question || item.front || item.title || "");
  }
  // Tells the page what changed, so it can show progress beside the viewer (DF-DEC-015).
  function announce(root, detail) {
    root.dispatchEvent(new CustomEvent("designforge-viewer:progress", { bubbles: true, detail: detail }));
  }
  // Spaced repetition: a card known again moves up a box and comes back after more days.
  const INTERVALS = [0, 1, 3, 7, 16, 35];
  const today = () => Math.floor(Date.now() / 86400000);

  function node(tag, className, text) {
    const el = document.createElement(tag);
    if (className) el.className = className;
    if (text !== undefined) el.textContent = text;
    return el;
  }

  // **bold** and *italic* of the book's own words, built as nodes (never parsed as markup).
  function inline(el, text) {
    const re = /\*\*(.+?)\*\*|\*(.+?)\*/g;
    let last = 0;
    let m;
    while ((m = re.exec(text))) {
      if (m.index > last) el.append(document.createTextNode(text.slice(last, m.index)));
      el.append(node(m[1] !== undefined ? "strong" : "em", "", m[1] !== undefined ? m[1] : m[2]));
      last = re.lastIndex;
    }
    if (last < text.length) el.append(document.createTextNode(text.slice(last)));
    return el;
  }

  function button(className, name, label, keyHint) {
    const b = node("button", "site-viewer-btn " + className);
    b.type = "button";
    b.setAttribute("aria-label", label);
    b.title = keyHint ? label + " (" + keyHint + ")" : label;
    b.innerHTML = icon(name);
    return b;
  }

  // Only relative paths and http(s) URLs are followed; anything else is dropped.
  function safeUrl(value, base) {
    if (typeof value !== "string" || !value) return "";
    try {
      const url = new URL(value, base);
      return url.protocol === "http:" || url.protocol === "https:" || url.protocol === "file:" ? url.href : "";
    } catch (error) {
      return "";
    }
  }

  // "Read 6.2.2" as a link to the source, or plain text when the item has no link.
  function source(item, base, t) {
    if (!item.cite && !item.link) return null;
    const href = safeUrl(item.link, base);
    const label = (item.cite ? t.read + " " + item.cite : t.read).trim();
    if (!href) return node("span", "site-viewer-source", label);
    const a = node("a", "site-viewer-source");
    a.href = href;
    a.target = "_blank";
    a.rel = "noopener";
    if (item.cite) a.setAttribute("data-viewer-section", String(item.cite));
    a.append(document.createTextNode(label + " "));
    const mark = node("span");
    mark.innerHTML = icon("open", 12);
    a.appendChild(mark);
    return a;
  }

  function load(root) {
    const inline = root.querySelector('script[type="application/json"]');
    if (inline) return Promise.resolve({ data: JSON.parse(inline.textContent), base: document.baseURI });
    const src = root.getAttribute("data-viewer-src");
    if (!src) return Promise.reject(new Error("no manifest"));
    const base = new URL(src, document.baseURI).href;
    return fetch(base).then((response) => {
      if (!response.ok) throw new Error("HTTP " + response.status);
      return response.json().then((data) => ({ data: data, base: base }));
    });
  }

  // The parts every mode shares: the stage, the control bar, full screen, downloads, keys, swipes.
  function shell(root, data, base, t) {
    root.textContent = "";
    root.classList.add("site-viewer-ready", "site-viewer-mode-" + data.mode);
    root.setAttribute("tabindex", "0");
    root.setAttribute("role", "region");
    root.setAttribute("aria-roledescription", data.mode === "slides" ? "carousel" : data.mode === "cards" ? t.cards : data.mode === "tour" ? t.tour : t.quiz);
    root.setAttribute("aria-label", String(data.title || t.thumbs));

    const main = node("div", "site-viewer-main");
    const stage = node(data.mode === "slides" ? "figure" : "div", "site-viewer-stage");
    main.appendChild(stage);

    const bar = node("div", "site-viewer-bar");
    const nav = node("div", "site-viewer-group");
    const prev = button("site-viewer-prev", "prev", t.prev, "\u2190");
    const counter = node("span", "site-viewer-counter");
    counter.setAttribute("aria-live", "polite");
    const next = button("site-viewer-next", "next", t.next, "\u2192");
    nav.append(prev, counter, next);
    const middle = node("div", "site-viewer-middle");
    const tools = node("div", "site-viewer-group");
    const fullBtn = button("site-viewer-full", "full", t.full, "F");
    tools.appendChild(fullBtn);
    const downloads = Array.isArray(data.downloads) ? data.downloads : [];
    if (downloads.length) tools.appendChild(node("span", "site-viewer-rule"));
    downloads.forEach((d) => {
      const href = safeUrl(d.href, base);
      if (!href) return;
      const a = node("a", "site-viewer-btn site-viewer-download");
      a.href = href;
      a.setAttribute("download", "");
      const label = (t.download + " " + String(d.label || d.format || "")).trim();
      a.setAttribute("aria-label", label);
      a.title = label;
      a.innerHTML = icon(ICONS[d.format] ? d.format : "download");
      tools.appendChild(a);
    });
    bar.append(nav, middle, tools);
    root.append(main, bar);

    // References: the manifest's related links (sections, chapters, other books, cases, study
    // material) in a panel over the stage, opened from the bar or with R.
    const groups = Array.isArray(data.related) ? data.related.filter((g) => g && Array.isArray(g.links) && g.links.length) : [];
    let toggleRefs = null;
    if (groups.length) {
      const panel = node("aside", "site-viewer-refs");
      panel.hidden = true;
      panel.setAttribute("aria-label", t.refs);
      const head = node("div", "site-viewer-refs-head");
      head.append(node("strong", "site-viewer-refs-title", t.refs));
      const close = button("site-viewer-refs-close", "close", t.close, "Esc");
      head.appendChild(close);
      panel.appendChild(head);
      groups.forEach((group) => {
        const section = node("section", "site-viewer-refs-group");
        if (group.title) section.appendChild(node("h3", "", String(group.title)));
        const list = node("ul");
        group.links.forEach((link) => {
          const href = safeUrl(link.href, base);
          if (!href) return;
          const li = node("li");
          const a = node("a", "", String(link.title || href));
          a.href = href;
          a.target = "_blank";
          a.rel = "noopener";
          if (link.section) a.setAttribute("data-viewer-section", String(link.section));
          li.appendChild(a);
          if (link.meta) li.appendChild(node("span", "site-viewer-refs-meta", String(link.meta)));
          list.appendChild(li);
        });
        section.appendChild(list);
        panel.appendChild(section);
      });
      main.appendChild(panel);
      const refsBtn = button("site-viewer-refs-toggle", "refs", t.refs, "R");
      refsBtn.setAttribute("aria-pressed", "false");
      refsBtn.setAttribute("aria-expanded", "false");
      tools.insertBefore(refsBtn, tools.firstChild);
      toggleRefs = (open) => {
        const show = typeof open === "boolean" ? open : panel.hidden;
        panel.hidden = !show;
        refsBtn.setAttribute("aria-pressed", show ? "true" : "false");
        refsBtn.setAttribute("aria-expanded", show ? "true" : "false");
        if (show) { const first = panel.querySelector("a"); if (first) first.focus({ preventScroll: true }); }
        else refsBtn.focus({ preventScroll: true });
      };
      refsBtn.addEventListener("click", () => toggleRefs());
      close.addEventListener("click", () => toggleRefs(false));
      panel.addEventListener("keydown", (event) => {
        if (event.key === "Escape") { toggleRefs(false); event.preventDefault(); event.stopPropagation(); }
      });
    }

    // Section preview: the section's text beside the stage instead of leaving the viewer.
    const sections = data.sections && typeof data.sections === "object" ? data.sections : {};
    const book = data.book && typeof data.book === "object" ? data.book : {};
    let closePeek = null;
    if (Object.keys(sections).length) {
      const peek = node("aside", "site-viewer-peek");
      peek.hidden = true;
      peek.setAttribute("role", "dialog");
      peek.setAttribute("aria-label", t.preview);
      main.appendChild(peek);
      let opener = null;
      closePeek = () => {
        if (peek.hidden) return false;
        peek.hidden = true;
        root.classList.remove("site-viewer-has-peek");
        if (opener && document.contains(opener)) opener.focus({ preventScroll: true });
        else root.focus({ preventScroll: true });
        return true;
      };
      const openPeek = (key, from) => {
        const s = Object.prototype.hasOwnProperty.call(sections, key) ? sections[key] : null;
        if (!s || typeof s !== "object") return false;
        opener = from || null;
        const refs = main.querySelector(".site-viewer-refs");
        if (toggleRefs && refs && !refs.hidden) toggleRefs(false);
        peek.textContent = "";
        const head = node("div", "site-viewer-peek-head");
        if (book.title) {
          const b = node("div", "site-viewer-peek-book");
          b.innerHTML = icon("book", 11);
          b.append(document.createTextNode(String(book.title)));
          head.appendChild(b);
        }
        if (s.trail) head.appendChild(node("div", "site-viewer-peek-trail", String(s.trail)));
        const title = node("h2", "site-viewer-peek-title");
        title.append(node("b", "", String(key)), document.createTextNode(String(s.title || "")));
        head.appendChild(title);
        const close = button("site-viewer-peek-close", "close", t.close, "Esc");
        close.addEventListener("click", () => closePeek());
        head.appendChild(close);
        const body = node("div", "site-viewer-peek-body");
        (Array.isArray(s.text) ? s.text : []).forEach((para) => body.appendChild(inline(node("p"), String(para))));
        const subs = Array.isArray(s.subsections) ? s.subsections : [];
        if (subs.length) {
          body.appendChild(node("div", "site-viewer-peek-label", t.inSection));
          const list = node("ul");
          subs.forEach((sub) => list.appendChild(node("li", "", String(sub))));
          body.appendChild(list);
        }
        const foot = node("div", "site-viewer-peek-foot");
        const href = safeUrl(s.href, base);
        if (href) {
          const go = node("a", "site-viewer-peek-go", t.openBook + " ");
          go.href = href;
          go.target = "_blank";
          go.rel = "noopener";
          const mark = node("span");
          mark.innerHTML = icon("open", 11);
          go.appendChild(mark);
          foot.appendChild(go);
        }
        if (book.edition) foot.appendChild(node("span", "site-viewer-peek-meta", t.edition + " " + String(book.edition)));
        peek.append(head, body, foot);
        peek.hidden = false;
        root.classList.add("site-viewer-has-peek");
        close.focus({ preventScroll: true });
        return true;
      };
      root.addEventListener("click", (event) => {
        const a = event.target.closest ? event.target.closest("a[data-viewer-section]") : null;
        if (!a || !root.contains(a) || event.ctrlKey || event.metaKey || event.shiftKey || event.button) return;
        if (openPeek(a.getAttribute("data-viewer-section"), a)) event.preventDefault();
      });
      peek.addEventListener("keydown", (event) => {
        if (event.key === "Escape") { closePeek(); event.preventDefault(); event.stopPropagation(); }
      });
    }

    // A visible way out of full screen, besides Esc and the bar's button.
    const exitBtn = node("button", "site-viewer-exit");
    exitBtn.type = "button";
    exitBtn.innerHTML = icon("close", 12);
    exitBtn.append(document.createTextNode(" " + t.exit + " "), node("kbd", "", "Esc"));
    root.appendChild(exitBtn);

    function toggleFull() {
      if (document.fullscreenElement === root) {
        if (document.exitFullscreen) document.exitFullscreen().catch(() => {});
      } else if (root.requestFullscreen) {
        root.requestFullscreen().catch(() => {});
      }
    }
    document.addEventListener("fullscreenchange", () => {
      const on = document.fullscreenElement === root;
      root.classList.toggle("site-viewer-fullscreen", on);
      fullBtn.innerHTML = icon(on ? "exit" : "full");
      fullBtn.setAttribute("aria-label", on ? t.exit : t.full);
      fullBtn.title = (on ? t.exit : t.full) + " (F)";
    });
    fullBtn.addEventListener("click", toggleFull);
    exitBtn.addEventListener("click", toggleFull);

    function animate() {
      if (reduced()) return;
      stage.classList.remove("site-viewer-enter");
      void stage.offsetWidth;
      stage.classList.add("site-viewer-enter");
    }
    return { main: main, stage: stage, prev: prev, next: next, counter: counter, middle: middle, tools: tools, toggleFull: toggleFull, toggleRefs: toggleRefs, closePeek: closePeek, animate: animate };
  }

  function bindKeys(root, single, handler, ui) {
    function onKey(event) {
      if (event.defaultPrevented || event.altKey || event.ctrlKey || event.metaKey) return;
      const target = event.target;
      if (target && (target.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(target.tagName))) return;
      if (event.key === "Escape" && ui.closePeek && ui.closePeek()) {
        event.preventDefault();
        return;
      }
      if (handler(event.key, target)) {
        event.preventDefault();
        return;
      }
      if (event.key === "f" || event.key === "F") {
        ui.toggleFull();
        event.preventDefault();
      } else if ((event.key === "r" || event.key === "R") && ui.toggleRefs) {
        ui.toggleRefs();
        event.preventDefault();
      }
    }
    // A viewer mounted again (a quiz review) replaces its keys instead of adding a second handler.
    if (root.viewerKeys) root.viewerKeys.target.removeEventListener("keydown", root.viewerKeys.handler);
    const target = single ? document : root;
    target.addEventListener("keydown", onKey);
    root.viewerKeys = { target: target, handler: onKey };
  }

  function bindSwipe(stage, go) {
    let startX = null;
    stage.addEventListener("pointerdown", (event) => { startX = event.clientX; });
    stage.addEventListener("pointerup", (event) => {
      if (startX === null) return;
      const dx = event.clientX - startX;
      startX = null;
      if (Math.abs(dx) > 50) go(dx < 0 ? 1 : -1);
    });
  }

  function hashIndex(hashName) {
    const match = hashName ? new RegExp("^#" + hashName + "-(\\d+)$").exec(location.hash) : null;
    return match ? Number(match[1]) - 1 : 0;
  }

  // A viewer writes its position into the address only once the reader has used a viewer, or
  // when the address already names a viewer position: a link to a section of the page (#quiz)
  // keeps its anchor, so the browser scrolls to it.
  let hashArmed = false;
  ["pointerdown", "keydown"].forEach((type) => document.addEventListener(type, () => { hashArmed = true; }, { capture: true, once: true }));
  function setHash(hashName, index) {
    if (!hashName || !history.replaceState) return;
    if (location.hash && !hashArmed && !/^#[a-z]+-\d+$/.test(location.hash)) return;
    history.replaceState(null, "", "#" + hashName + "-" + (index + 1));
  }

  // Slides: an image each, with thumbnails and speaker notes.
  function mountSlides(root, data, base, single, t) {
    const items = data.items;
    const label = t.slide;
    const aspect = String(data.aspect || "16:9").split(":").map(Number);
    if (aspect.length === 2 && aspect[0] > 0 && aspect[1] > 0) root.style.setProperty("--viewer-aspect", aspect[0] + " / " + aspect[1]);
    const hashName = root.getAttribute("data-viewer-hash") || (single ? "slide" : "");
    const ui = shell(root, data, base, t);
    root.setAttribute("aria-roledescription", "carousel");
    const img = node("img", "site-viewer-image");
    img.decoding = "async";
    ui.stage.appendChild(img);
    const notes = node("aside", "site-viewer-notes");
    notes.hidden = true;
    notes.append(node("strong", "site-viewer-notes-title", t.notes));
    const notesText = node("p", "site-viewer-notes-text");
    notes.appendChild(notesText);
    ui.main.appendChild(notes);

    const thumbs = node("div", "site-viewer-thumbs");
    thumbs.setAttribute("role", "group");
    thumbs.setAttribute("aria-label", t.thumbs);
    ui.middle.replaceWith(thumbs);
    const thumbButtons = items.map((item, index) => {
      const b = node("button", "site-viewer-thumb");
      b.type = "button";
      b.setAttribute("aria-label", label + " " + (index + 1) + (item.title ? ": " + item.title : ""));
      const small = node("img");
      small.loading = "lazy";
      small.alt = "";
      small.src = safeUrl(item.thumb || item.image, base);
      b.appendChild(small);
      b.addEventListener("click", () => show(index, true));
      thumbs.appendChild(b);
      return b;
    });
    const notesBtn = button("site-viewer-notes-toggle", "notes", t.notes, "N");
    notesBtn.setAttribute("aria-pressed", "false");
    ui.tools.insertBefore(notesBtn, ui.tools.firstChild);

    let current = -1;
    function show(index, focusThumb) {
      const i = Math.max(0, Math.min(items.length - 1, index));
      if (i === current) return;
      current = i;
      const item = items[i];
      img.src = safeUrl(item.image, base);
      img.alt = String(item.text || item.title || label + " " + (i + 1));
      if (item.width && item.height) {
        img.width = item.width;
        img.height = item.height;
      }
      ui.counter.textContent = (i + 1) + " / " + items.length;
      notesText.textContent = item.notes ? String(item.notes) : t.noNotes;
      ui.prev.disabled = i === 0;
      ui.next.disabled = i === items.length - 1;
      thumbButtons.forEach((b, k) => b.setAttribute("aria-current", k === i ? "true" : "false"));
      const active = thumbButtons[i];
      if (active) active.scrollIntoView({ block: "nearest", inline: "nearest", behavior: reduced() ? "auto" : "smooth" });
      if (focusThumb && active) active.focus({ preventScroll: true });
      ui.animate();
      const following = items[i + 1];
      if (following) new Image().src = safeUrl(following.image, base);
      setHash(hashName, i);
    }

    function toggleNotes() {
      notes.hidden = !notes.hidden;
      notesBtn.setAttribute("aria-pressed", notes.hidden ? "false" : "true");
      root.classList.toggle("site-viewer-with-notes", !notes.hidden);
    }

    ui.prev.addEventListener("click", () => show(current - 1));
    ui.next.addEventListener("click", () => show(current + 1));
    notesBtn.addEventListener("click", toggleNotes);
    bindKeys(root, single, (key, target) => {
      if (key === "ArrowRight" || key === "PageDown" || (key === " " && target === root)) show(current + 1);
      else if (key === "ArrowLeft" || key === "PageUp") show(current - 1);
      else if (key === "Home") show(0);
      else if (key === "End") show(items.length - 1);
      else if ((key === "n" || key === "N")) toggleNotes();
      else if (key === "Escape" && !notes.hidden) toggleNotes();
      else return false;
      return true;
    }, ui);
    bindSwipe(ui.stage, (step) => show(current + step));
    show(hashIndex(hashName));
  }

  function progress(t) {
    const wrap = node("div", "site-viewer-progress");
    const track = node("div", "site-viewer-progress-track");
    const fill = node("div", "site-viewer-progress-fill");
    track.appendChild(fill);
    const label = node("span", "site-viewer-progress-label");
    wrap.append(track, label);
    return {
      el: wrap,
      set: (done, total, text) => {
        fill.style.width = (total ? Math.round((100 * done) / total) : 0) + "%";
        label.textContent = text;
      },
    };
  }

  // Cards: front first; flip to check the back; "again" sends the card to the end of the pile.
  function mountCards(root, data, base, single, t) {
    const items = data.items;
    const hashName = root.getAttribute("data-viewer-hash") || (single ? "card" : "");
    const ui = shell(root, data, base, t);
    const bar = progress(t);
    ui.middle.appendChild(bar.el);
    const shuffleBtn = button("site-viewer-shuffle", "shuffle", t.shuffle, "S");
    ui.tools.insertBefore(shuffleBtn, ui.tools.firstChild);

    const card = node("button", "site-viewer-card");
    card.type = "button";
    card.setAttribute("aria-pressed", "false");
    card.title = t.flipHint;
    const inner = node("span", "site-viewer-card-inner");
    const front = node("span", "site-viewer-card-face site-viewer-card-front");
    const back = node("span", "site-viewer-card-face site-viewer-card-back");
    inner.append(front, back);
    card.appendChild(inner);
    const actions = node("div", "site-viewer-card-actions");
    const flipBtn = button("site-viewer-flip", "flip", t.flip, "Space");
    const againBtn = button("site-viewer-again", "again", t.again, "1");
    const knowBtn = button("site-viewer-know", "know", t.know, "2");
    const sourceSlot = node("span", "site-viewer-card-source");
    actions.append(againBtn, flipBtn, knowBtn, sourceSlot);
    ui.stage.append(card, actions);

    let order = items.map((_, i) => i);
    const learned = new Set();
    let current = -1;
    let flipped = false;
    const saved = memory(data);
    let boxes = {};
    if (saved) {
      const state = saved.read();
      boxes = state.boxes && typeof state.boxes === "object" ? state.boxes : {};
      const known = new Set(Array.isArray(state.learned) ? state.learned : []);
      items.forEach((item, i) => { if (known.has(itemKey(item))) learned.add(i); });
      // Cards due today first (oldest first), then cards never seen, then the ones not due yet.
      const rank = (i) => {
        const b = boxes[itemKey(items[i])];
        if (!b) return [1, 0];
        return b.due <= today() ? [0, b.due] : [2, b.due];
      };
      order.sort((a, b) => { const x = rank(a), y = rank(b); return x[0] - y[0] || x[1] - y[1] || a - b; });
    }
    function dueCount() {
      return items.filter((item) => { const b = boxes[itemKey(item)]; return b && b.due <= today(); }).length;
    }
    function label() {
      let text = learned.size + " / " + items.length + " " + t.learned;
      if (saved && dueCount()) text += " \u00b7 " + t.due.replace("{n}", dueCount());
      return text;
    }
    function save() {
      announce(root, { mode: "cards", learned: learned.size, total: items.length, due: dueCount() });
      if (!saved) return;
      saved.write({ learned: [...learned].map((i) => itemKey(items[i])), total: items.length, boxes: boxes });
    }
    function schedule(index, knew) {
      const key = itemKey(items[index]);
      const box = knew ? Math.min(((boxes[key] || {}).box || 0) + 1, INTERVALS.length - 1) : 0;
      boxes[key] = { box: box, due: today() + INTERVALS[box] };
    }
    if (saved) {
      const resetBtn = button("site-viewer-reset", "again", t.reset);
      ui.tools.insertBefore(resetBtn, shuffleBtn.nextSibling);
      resetBtn.addEventListener("click", () => {
        learned.clear();
        boxes = {};
        saved.clear();
        show(current);
      });
    }

    function face(el, kind, text, label) {
      el.textContent = "";
      el.appendChild(node("span", "site-viewer-kind", kind ? String(kind) : label));
      el.appendChild(node("span", "site-viewer-card-text", String(text || "")));
    }

    function setFlipped(on) {
      flipped = on;
      card.classList.toggle("is-flipped", on);
      card.setAttribute("aria-pressed", on ? "true" : "false");
      front.setAttribute("aria-hidden", on ? "true" : "false");
      back.setAttribute("aria-hidden", on ? "false" : "true");
      againBtn.disabled = !on;
      knowBtn.disabled = !on;
    }

    function show(position) {
      const p = Math.max(0, Math.min(order.length - 1, position));
      current = p;
      const item = items[order[p]];
      face(front, item.kind, item.front, t.front);
      face(back, item.kind, item.back, t.back);
      card.setAttribute("aria-label", t.card + " " + (p + 1) + ": " + String(item.front || ""));
      sourceSlot.textContent = "";
      const src = source(item, base, t);
      if (src) sourceSlot.appendChild(src);
      setFlipped(false);
      ui.counter.textContent = (p + 1) + " / " + order.length;
      ui.prev.disabled = p === 0;
      ui.next.disabled = p === order.length - 1;
      bar.set(learned.size, items.length, label());
      ui.animate();
      setHash(hashName, p);
    }

    function flip() { setFlipped(!flipped); }
    function know() {
      if (!flipped) return;
      learned.add(order[current]);
      schedule(order[current], true);
      save();
      if (current < order.length - 1) show(current + 1);
      else show(current);
    }
    function again() {
      if (!flipped) return;
      const index = order.splice(current, 1)[0];
      order.push(index);
      learned.delete(index);
      schedule(index, false);
      save();
      show(Math.min(current, order.length - 1));
    }
    function shuffle() {
      for (let i = order.length - 1; i > 0; i -= 1) {
        const j = Math.floor(Math.random() * (i + 1));
        const swap = order[i];
        order[i] = order[j];
        order[j] = swap;
      }
      show(0);
    }

    card.addEventListener("click", flip);
    flipBtn.addEventListener("click", flip);
    knowBtn.addEventListener("click", know);
    againBtn.addEventListener("click", again);
    shuffleBtn.addEventListener("click", shuffle);
    ui.prev.addEventListener("click", () => show(current - 1));
    ui.next.addEventListener("click", () => show(current + 1));
    bindKeys(root, single, (key, target) => {
      if (key === "ArrowRight" || key === "PageDown") show(current + 1);
      else if (key === "ArrowLeft" || key === "PageUp") show(current - 1);
      else if (key === "Home") show(0);
      else if (key === "End") show(order.length - 1);
      else if ((key === " " || key === "Enter") && (target === root || target === document.body)) flip();
      else if (key === "1") again();
      else if (key === "2") know();
      else if (key === "s" || key === "S") shuffle();
      else return false;
      return true;
    }, ui);
    bindSwipe(card, (step) => show(current + step));
    show(hashIndex(hashName));
  }

  // Quiz: one question at a time; an answer is final, shows the right option and where to read more.
  function mountQuiz(root, data, base, single, t, reviewing) {
    const items = data.items;
    const hashName = root.getAttribute("data-viewer-hash") || (single ? "question" : "");
    const ui = shell(root, data, base, t);
    const bar = progress(t);
    ui.middle.appendChild(bar.el);
    const chosen = items.map(() => null);
    let current = -1;
    const saved = memory(data);
    if (saved && !reviewing) {
      const answers = saved.read().answers || {};
      items.forEach((item, i) => {
        const k = answers[itemKey(item)];
        if (Number.isInteger(k) && k >= 0 && k < (item.options || []).length) chosen[i] = k;
      });
    }
    function save() {
      announce(root, { mode: "quiz", answered: answered(), right: score(), total: items.length, review: !!reviewing });
      if (!saved) return;
      const state = saved.read();
      const before = state.answers || {};
      const answers = {};
      Object.keys(before).forEach((key) => { answers[key] = before[key]; });
      items.forEach((item, i) => {
        if (chosen[i] === null) delete answers[itemKey(item)];
        else answers[itemKey(item)] = chosen[i];
      });
      if (reviewing) {
        // A review answers a few questions again: the chapter's totals are recounted from all answers.
        let right = 0;
        let count = 0;
        (data.all || items).forEach((item) => {
          const k = answers[itemKey(item)];
          if (k === undefined) return;
          count += 1;
          if (k === item.answer) right += 1;
        });
        saved.write({ answers: answers, answered: count, right: right, total: state.total || items.length });
      } else saved.write({ answers: answers, answered: answered(), right: score(), total: items.length });
    }

    function score() {
      return chosen.reduce((sum, choice, i) => sum + (choice !== null && choice === items[i].answer ? 1 : 0), 0);
    }
    function answered() {
      return chosen.filter((choice) => choice !== null).length;
    }
    function updateBar() {
      bar.set(answered(), items.length, t.score + " " + score() + " / " + answered());
    }

    function renderQuestion(i) {
      const item = items[i];
      ui.stage.textContent = "";
      const box = node("div", "site-viewer-question");
      box.appendChild(node("span", "site-viewer-kind", item.kind ? String(item.kind) : t.question + " " + (i + 1)));
      const prompt = node("p", "site-viewer-question-text", String(item.question || ""));
      if (item.context) {
        prompt.appendChild(document.createTextNode(" "));
        prompt.appendChild(node("span", "site-viewer-context", "(" + String(item.context) + ")"));
      }
      prompt.id = "site-viewer-q-" + i;
      box.appendChild(prompt);
      const list = node("div", "site-viewer-options");
      list.setAttribute("role", "group");
      list.setAttribute("aria-labelledby", prompt.id);
      const feedback = node("p", "site-viewer-feedback");
      feedback.setAttribute("aria-live", "polite");
      const buttons = (item.options || []).map((text, k) => {
        const b = node("button", "site-viewer-option");
        b.type = "button";
        b.appendChild(node("span", "site-viewer-letter", LETTERS[k]));
        b.appendChild(node("span", "site-viewer-option-text", String(text)));
        b.addEventListener("click", () => choose(i, k));
        list.appendChild(b);
        return b;
      });
      box.append(list, feedback);
      ui.stage.appendChild(box);
      const choice = chosen[i];
      if (choice !== null) {
        buttons.forEach((b, k) => {
          b.disabled = true;
          if (k === item.answer) b.classList.add("is-right");
          else if (k === choice) b.classList.add("is-wrong");
          b.setAttribute("aria-pressed", k === choice ? "true" : "false");
        });
        feedback.textContent = choice === item.answer ? t.right : t.wrong + " " + LETTERS[item.answer] + ".";
        feedback.classList.add(choice === item.answer ? "is-right" : "is-wrong");
        const src = source(item, base, t);
        if (src) {
          feedback.appendChild(document.createTextNode(" "));
          feedback.appendChild(src);
        }
        if (item.explanation) box.appendChild(node("p", "site-viewer-explanation", String(item.explanation)));
      }
      return buttons;
    }

    function renderResult() {
      ui.stage.textContent = "";
      const box = node("div", "site-viewer-question site-viewer-result");
      const head = node("span", "site-viewer-result-icon");
      head.innerHTML = icon("trophy", 36);
      box.appendChild(head);
      box.appendChild(node("span", "site-viewer-kind", t.result));
      if (answered() < items.length) {
        box.appendChild(node("p", "site-viewer-question-text", t.unanswered));
      } else {
        box.appendChild(node("p", "site-viewer-question-text", t.scored.replace("{right}", score()).replace("{total}", items.length)));
        const missed = items.filter((item, i) => chosen[i] !== item.answer);
        if (!missed.length) box.appendChild(node("p", "site-viewer-feedback is-right", t.allRight));
        else {
          box.appendChild(node("strong", "site-viewer-reread-title", t.reread));
          const list = node("ul", "site-viewer-reread");
          const seen = new Set();
          missed.forEach((item) => {
            const key = String(item.cite || item.link || "");
            if (!key || seen.has(key)) return;
            seen.add(key);
            const li = node("li");
            const src = source(item, base, t);
            if (src) li.appendChild(src);
            list.appendChild(li);
          });
          box.appendChild(list);
        }
      }
      const missedItems = answered() === items.length ? items.filter((item, i) => chosen[i] !== item.answer) : [];
      if (missedItems.length) {
        const review = node("button", "site-viewer-restart site-viewer-review", t.missed + " (" + missedItems.length + ")");
        review.type = "button";
        review.addEventListener("click", () => {
          mountQuiz(root, Object.assign({}, data, { items: missedItems, all: data.all || items }), base, single, t, true);
          root.focus({ preventScroll: true });
        });
        box.appendChild(review);
      }
      const restart = node("button", "site-viewer-restart", t.again2);
      restart.type = "button";
      restart.addEventListener("click", () => {
        chosen.fill(null);
        save();
        show(0);
      });
      box.appendChild(restart);
      ui.stage.appendChild(box);
    }

    let buttons = [];
    function show(index) {
      const i = Math.max(0, Math.min(items.length, index));
      current = i;
      if (i === items.length) {
        buttons = [];
        renderResult();
        ui.counter.textContent = t.result;
      } else {
        buttons = renderQuestion(i);
        ui.counter.textContent = (i + 1) + " / " + items.length;
      }
      ui.prev.disabled = i === 0;
      ui.next.disabled = i === items.length;
      updateBar();
      ui.animate();
      setHash(hashName, i);
    }

    function choose(i, k) {
      if (chosen[i] !== null) return;
      chosen[i] = k;
      save();
      buttons = renderQuestion(i);
      updateBar();
      const nextBtn = ui.next;
      if (nextBtn && !nextBtn.disabled) nextBtn.focus({ preventScroll: true });
    }

    ui.prev.addEventListener("click", () => show(current - 1));
    ui.next.addEventListener("click", () => show(current + 1));
    bindKeys(root, single, (key) => {
      if (key === "ArrowRight" || key === "PageDown") show(current + 1);
      else if (key === "ArrowLeft" || key === "PageUp") show(current - 1);
      else if (key === "Home") show(0);
      else if (key === "End") show(items.length);
      else if (current < items.length && /^[1-6]$/.test(key) && Number(key) <= buttons.length) choose(current, Number(key) - 1);
      else if (current < items.length && /^[a-fA-F]$/.test(key) && LETTERS.indexOf(key.toUpperCase()) < buttons.length) choose(current, LETTERS.indexOf(key.toUpperCase()));
      else return false;
      return true;
    }, ui);
    show(Math.min(hashIndex(hashName), items.length - 1));
  }

  // Tour: a guided walk through a chapter, one step at a time, with a row of numbered steps; the
  // steps seen and the last one open are kept when the manifest names a `store`.
  function mountTour(root, data, base, single, t) {
    const items = data.items;
    const hashName = root.getAttribute("data-viewer-hash") || (single ? "step" : "");
    const ui = shell(root, data, base, t);
    const bar = progress(t);
    ui.middle.appendChild(bar.el);
    const saved = memory(data);
    const seen = new Set();
    let resume = 0;
    if (saved) {
      const state = saved.read();
      const keys = new Set(Array.isArray(state.seen) ? state.seen : []);
      items.forEach((item, i) => {
        if (keys.has(itemKey(item))) seen.add(i);
        if (state.at && itemKey(item) === state.at) resume = i;
      });
      const resetBtn = button("site-viewer-reset", "again", t.reset);
      ui.tools.insertBefore(resetBtn, ui.tools.firstChild);
      resetBtn.addEventListener("click", () => {
        seen.clear();
        saved.clear();
        current = -1;
        show(0);
      });
    }
    const steps = node("ol", "site-viewer-steps");
    steps.setAttribute("aria-label", t.steps);
    const stepButtons = items.map((item, i) => {
      const li = node("li");
      const b = node("button", "site-viewer-step", String(i + 1));
      b.type = "button";
      b.title = String(item.title || t.step + " " + (i + 1));
      b.setAttribute("aria-label", t.step + " " + (i + 1) + ": " + String(item.title || ""));
      b.addEventListener("click", () => show(i));
      li.appendChild(b);
      steps.appendChild(li);
      return b;
    });
    const panel = node("div", "site-viewer-question site-viewer-tour-step");
    ui.stage.append(steps, panel);

    let current = -1;
    function render(item, i) {
      panel.textContent = "";
      panel.appendChild(node("span", "site-viewer-kind", item.kind ? String(item.kind) : t.step + " " + (i + 1)));
      panel.appendChild(node("p", "site-viewer-question-text", String(item.title || "")));
      (Array.isArray(item.paragraphs) ? item.paragraphs : []).forEach((para) => {
        panel.appendChild(inline(node("p", "site-viewer-tour-text"), String(para)));
      });
      const points = Array.isArray(item.points) ? item.points : [];
      if (points.length) {
        const list = node("ul", "site-viewer-tour-points");
        points.forEach((point) => list.appendChild(inline(node("li"), String(point))));
        panel.appendChild(list);
      }
      const src = source(item, base, t);
      if (src) {
        const foot = node("p", "site-viewer-feedback");
        foot.appendChild(src);
        panel.appendChild(foot);
      }
    }
    function show(index) {
      const i = Math.max(0, Math.min(items.length - 1, index));
      current = i;
      seen.add(i);
      render(items[i], i);
      stepButtons.forEach((b, k) => {
        b.classList.toggle("is-seen", seen.has(k));
        b.setAttribute("aria-current", k === i ? "step" : "false");
      });
      ui.counter.textContent = (i + 1) + " / " + items.length;
      ui.prev.disabled = i === 0;
      ui.next.disabled = i === items.length - 1;
      bar.set(seen.size, items.length, seen.size === items.length ? t.tourDone : seen.size + " / " + items.length + " " + t.seen);
      if (saved) saved.write({ seen: [...seen].map((k) => itemKey(items[k])), at: itemKey(items[i]), total: items.length });
      ui.animate();
      setHash(hashName, i);
    }

    ui.prev.addEventListener("click", () => show(current - 1));
    ui.next.addEventListener("click", () => show(current + 1));
    bindKeys(root, single, (key) => {
      if (key === "ArrowRight" || key === "PageDown") show(current + 1);
      else if (key === "ArrowLeft" || key === "PageUp") show(current - 1);
      else if (key === "Home") show(0);
      else if (key === "End") show(items.length - 1);
      else return false;
      return true;
    }, ui);
    bindSwipe(ui.stage, (step) => show(current + step));
    const fromHash = hashIndex(hashName);
    show(fromHash > 0 ? fromHash : resume);
  }

  function mount(root, data, base, single) {
    const items = Array.isArray(data.items) ? data.items : [];
    if (!MODES.has(data.mode) || !items.length) throw new Error("unsupported manifest");
    const lang = String(data.language || document.documentElement.lang || "en").slice(0, 2);
    const t = LABELS[lang] || LABELS.en;
    if (data.mode === "cards") mountCards(root, data, base, single, t);
    else if (data.mode === "tour") mountTour(root, data, base, single, t);
    else if (data.mode === "quiz") mountQuiz(root, data, base, single, t);
    else mountSlides(root, data, base, single, t);
  }

  function start() {
    const roots = Array.from(document.querySelectorAll(".site-viewer"));
    roots.forEach((root) => {
      load(root)
        .then((loaded) => mount(root, loaded.data, loaded.base, roots.length === 1))
        .catch(() => {
          const lang = String(document.documentElement.lang || "en").slice(0, 2);
          const message = node("p", "site-viewer-error", (LABELS[lang] || LABELS.en).failed);
          root.appendChild(message);
        });
    });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
