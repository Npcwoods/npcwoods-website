<?php
/**
 * Plugin Name: NPCWoods Static Pages
 * Description: Serves standalone HTML for state landing pages, conditions hub, and sitemap
 */
add_action( "template_redirect", function() {
    // Nested series pages need path matching (their stop slugs repeat across series,
    // and /learn/screening-labs/ shares a slug with the /screening-labs/ offer page).
    $path_map = array(
        "/learn/screening-labs/" => "learn/screening-labs/index.html",
        "/learn/screening-labs/metabolic-panel/" => "learn/screening-labs/metabolic-panel/index.html",
        "/learn/screening-labs/cholesterol/" => "learn/screening-labs/cholesterol/index.html",
        "/learn/screening-labs/a1c/" => "learn/screening-labs/a1c/index.html",
        "/learn/screening-labs/thyroid/" => "learn/screening-labs/thyroid/index.html",
        "/learn/screening-labs/cbc/" => "learn/screening-labs/cbc/index.html",
        "/learn/screening-labs/who-and-how-often/" => "learn/screening-labs/who-and-how-often/index.html",
        "/learn/screening-labs/reading-results/" => "learn/screening-labs/reading-results/index.html",
        "/learn/mastitis/" => "learn/mastitis/index.html",
        "/learn/mastitis/how-it-starts/" => "learn/mastitis/how-it-starts/index.html",
        "/learn/mastitis/what-it-feels-like/" => "learn/mastitis/what-it-feels-like/index.html",
        "/learn/mastitis/lookalikes/" => "learn/mastitis/lookalikes/index.html",
        "/learn/mastitis/comfort-at-home/" => "learn/mastitis/comfort-at-home/index.html",
        "/learn/mastitis/red-flags/" => "learn/mastitis/red-flags/index.html",
        "/learn/mastitis/keep-feeding/" => "learn/mastitis/keep-feeding/index.html",
        "/learn/mastitis/text-vs-in-person/" => "learn/mastitis/text-vs-in-person/index.html",
        "/ski-trip-sick/" => "ski-trip-sick/index.html",
        "/ski-trip-sick/park-city-ut/" => "ski-trip-sick/park-city-ut/index.html",
        "/ski-trip-sick/breckenridge-co/" => "ski-trip-sick/breckenridge-co/index.html",
        "/ski-trip-sick/aspen-co/" => "ski-trip-sick/aspen-co/index.html",
    );
    $req_path = trailingslashit( (string) parse_url( $_SERVER["REQUEST_URI"], PHP_URL_PATH ) );
    if ( isset( $path_map[ $req_path ] ) ) {
        $html_file = ABSPATH . $path_map[ $req_path ];
        if ( file_exists( $html_file ) ) {
            header( "Content-Type: text/html; charset=UTF-8" );
            header( "Strict-Transport-Security: max-age=31536000; includeSubDomains; preload" );
            header( "X-Content-Type-Options: nosniff" );
            header( "X-Frame-Options: SAMEORIGIN" );
            header( "Referrer-Policy: strict-origin-when-cross-origin" );
            readfile( $html_file );
            exit;
        }
    }

    $page_map = array(
        "faq" => "faq/index.html",
        "cheap-urgent-care-no-insurance" => "cheap-urgent-care-no-insurance/index.html",
        "arizona-telemedicine" => "arizona-telemedicine/index.html",
        "arizona-uti-treatment" => "arizona-uti-treatment/index.html",
        "conditions"             => "conditions/index.html",
        "sitemap"                => "sitemap/index.html",
        "uti-treatment"          => "uti-treatment/index.html",
        "sinus-infection-treatment" => "sinus-infection-treatment/index.html",
        "cold-sore-treatment"    => "cold-sore-treatment/index.html",
        "colorado-telemedicine"  => "colorado-telemedicine/index.html",
        "georgia-telemedicine"   => "georgia-telemedicine/index.html",
        "idaho-telemedicine"     => "idaho-telemedicine/index.html",
        "iowa-telemedicine"      => "iowa-telemedicine/index.html",
        "montana-telemedicine"   => "montana-telemedicine/index.html",
        "nevada-telemedicine"    => "nevada-telemedicine/index.html",
        "new-mexico-telemedicine"=> "new-mexico-telemedicine/index.html",
        "north-carolina-telemedicine" => "north-carolina-telemedicine/index.html",
        "oregon-telemedicine"    => "oregon-telemedicine/index.html",
        "utah-telemedicine"      => "utah-telemedicine/index.html",
        "washington-telemedicine" => "washington-telemedicine/index.html",
        "trust-video"            => "trust-video/index.html",
        "ed-treatment"           => "ed-treatment/index.html",        "pricing"                    => "pricing/index.html",        "credentials"                => "credentials/index.html",
        "do-i-need-antibiotics-sinus-infection" => "do-i-need-antibiotics-sinus-infection/index.html",

        "real-care"              => "real-care/index.html",
        "notice-of-privacy-practices" => "notice-of-privacy-practices/index.html",
        "what-is-async-telemedicine" => "what-is-async-telemedicine/index.html",
        "athens-saturday-text-visit" => "athens-saturday-text-visit/index.html",
        "florida-vacation-sick-text-visit" => "florida-vacation-sick-text-visit/index.html",
        "florida-beach-sick-text-visit" => "florida-beach-sick-text-visit/index.html",
        "seattle-gameday-text-visit" => "seattle-gameday-text-visit/index.html",
        "seattle-needle-text-visit" => "seattle-needle-text-visit/index.html",
        "panama-city-beach-text-visit" => "panama-city-beach-text-visit/index.html",
        "vegas-strip-text-visit" => "vegas-strip-text-visit/index.html",
        "salt-lake-ski-text-visit" => "salt-lake-ski-text-visit/index.html",
        "out-of-town-medication-refill" => "out-of-town-medication-refill/index.html",
        "sick-on-vacation-text-visit" => "sick-on-vacation-text-visit/index.html",
        "travel-telehealth-text-visit" => "travel-telehealth-text-visit/index.html",
        "text-only-telehealth" => "text-only-telehealth/index.html",
        "sick-on-new-years" => "sick-on-new-years/index.html",
        "provo-y-text-visit" => "provo-y-text-visit/index.html",
        "bozeman-text-visit" => "bozeman-text-visit/index.html",
        "red-rocks-text-visit" => "red-rocks-text-visit/index.html",
        "denver-sunday-text-visit" => "denver-sunday-text-visit/index.html",

        "san-juan-county-text-visit" => "san-juan-county-text-visit/index.html",
        "torrance-county-text-visit" => "torrance-county-text-visit/index.html",
        "pershing-county-text-visit" => "pershing-county-text-visit/index.html",
        "baker-county-text-visit" => "baker-county-text-visit/index.html",
    "colfax-county-text-visit" => "colfax-county-text-visit/index.html",
    "humboldt-county-text-visit" => "humboldt-county-text-visit/index.html",
    "emery-county-text-visit" => "emery-county-text-visit/index.html",
    "park-county-text-visit" => "park-county-text-visit/index.html",
    "winnebago-county-text-visit" => "winnebago-county-text-visit/index.html",
    "lincoln-county-text-visit" => "lincoln-county-text-visit/index.html",
    "rosebud-county-text-visit" => "rosebud-county-text-visit/index.html",
    "costilla-county-text-visit" => "costilla-county-text-visit/index.html",
    "storey-county-text-visit" => "storey-county-text-visit/index.html",
    "mckinley-county-text-visit" => "mckinley-county-text-visit/index.html",
    "baca-county-text-visit" => "baca-county-text-visit/index.html",
    "wayne-county-text-visit" => "wayne-county-text-visit/index.html",
    "closest-urgent-care" => "closest-urgent-care/index.html",
    "teton-county-text-visit" => "teton-county-text-visit/index.html",
    "lander-county-text-visit" => "lander-county-text-visit/index.html",
    "taylor-county-text-visit" => "taylor-county-text-visit/index.html",
    "guadalupe-county-text-visit" => "guadalupe-county-text-visit/index.html",
    "conejos-county-text-visit" => "conejos-county-text-visit/index.html",
    "mineral-county-text-visit" => "mineral-county-text-visit/index.html",
    "rich-county-text-visit" => "rich-county-text-visit/index.html",
    "island-county-text-visit" => "island-county-text-visit/index.html",
    "rio-arriba-county-text-visit" => "rio-arriba-county-text-visit/index.html",
    "dolores-county-text-visit" => "dolores-county-text-visit/index.html",
    "liberty-county-text-visit" => "liberty-county-text-visit/index.html",
    "greene-county-text-visit" => "greene-county-text-visit/index.html",
    "boise-county-text-visit" => "boise-county-text-visit/index.html",
    "eureka-county-text-visit" => "eureka-county-text-visit/index.html",
    "washington-uti-treatment" => "washington-uti-treatment/index.html",
    "screening-labs" => "screening-labs/index.html",
    "mastitis-treatment" => "mastitis-treatment/index.html",
    "acne-treatment" => "acne-treatment/index.html",
    "seasick-patch" => "seasick-patch/index.html",
    "urgent-care-cost" => "urgent-care-cost/index.html",
    "no-insurance" => "no-insurance/index.html",
    );

    $slug = get_post_field( "post_name", get_queried_object_id() );

    if ( ( is_page() || is_single() ) && isset( $page_map[ $slug ] ) ) {
        $html_file = ABSPATH . $page_map[ $slug ];
        if ( file_exists( $html_file ) ) {
            header( "Content-Type: text/html; charset=UTF-8" );
            header( "Strict-Transport-Security: max-age=31536000; includeSubDomains; preload" );
            header( "X-Content-Type-Options: nosniff" );
            header( "X-Frame-Options: SAMEORIGIN" );
            header( "Referrer-Policy: strict-origin-when-cross-origin" );
            readfile( $html_file );
            exit;
        }
    }
}, 1 );

/**
 * Christmas 2026 closure banner (kitchen, 2026-12-06).
 *
 * Sitewide notice for Dec 23, 2026 12:00 AM ET through Dec 25, 2026 11:59 PM ET
 * (America/New_York). Markup is always injected so Rocket's full-page cache
 * cannot leave a stale show/hide decision in the HTML.
 *
 * Cache approach:
 * - A server-only date check would be wrong on a cache hit: a page cached
 *   on Dec 22 would hide the banner during the closing, and a page cached
 *   on Dec 24 would keep showing it on Dec 26.
 * - So the banner HTML/CSS/JS is always in the page. A tiny synchronous
 *   script in <head> adds or removes the html.npcwoods-closed-xmas class
 *   from Date.now() vs the ET window (and a session dismiss flag) before
 *   first paint, so there is no layout shift under a stale cache.
 * - The server also adds that class when it generates a page during the
 *   real window, for visitors with JavaScript off on a fresh/uncached
 *   response. The preview query flag is JS-only so a preview URL cannot
 *   be stored as the cached default page.
 * - Preview: append ?npcwoods_closure_preview=1 to force the banner on.
 */
function npcwoods_closure_banner_timezone() {
	try {
		return new DateTimeZone( 'America/New_York' );
	} catch ( Exception $e ) {
		if ( function_exists( 'wp_timezone' ) ) {
			return wp_timezone();
		}
		return new DateTimeZone( 'UTC' );
	}
}

/**
 * True only during the real closing window. Does not honor the preview flag
 * (that flag is client-side only, so it cannot poison Rocket's page cache).
 */
function npcwoods_closure_banner_window_active( $now = null ) {
	$tz    = npcwoods_closure_banner_timezone();
	$now   = $now instanceof DateTimeInterface ? $now : new DateTimeImmutable( 'now', $tz );
	if ( $now->getTimezone()->getName() !== $tz->getName() ) {
		$now = new DateTimeImmutable( $now->format( 'c' ) );
		$now = $now->setTimezone( $tz );
	}
	$start = new DateTimeImmutable( '2026-12-23 00:00:00', $tz );
	// Inclusive of 11:59 PM ET on Dec 25; hides at the first moment of Dec 26.
	$end   = new DateTimeImmutable( '2026-12-26 00:00:00', $tz );
	return ( $now >= $start && $now < $end );
}

function npcwoods_closure_banner_head_assets() {
	// Markers NPCWOODS_CLOSURE_HEAD_START / NPCWOODS_CLOSURE_HEAD_END are
	// used by scripts/build-vercel-preview-site.py (Vercel has no PHP).
	return <<<'HTML'
<!-- NPCWOODS_CLOSURE_HEAD_START -->
<style id="npcwoods-closure-banner-css">
.npcwoods-closure-banner{display:none;box-sizing:border-box;width:100%;max-width:100%;overflow:hidden;background:#f5a524;color:#111;border-bottom:1px solid #c48412;z-index:10050}
html.npcwoods-closed-xmas .npcwoods-closure-banner{display:block}
.npcwoods-closure-banner__inner{display:flex;align-items:center;gap:8px;box-sizing:border-box;width:100%;max-width:1120px;margin:0 auto;padding:8px 12px 8px 16px}
.npcwoods-closure-banner__text{flex:1 1 auto;min-width:0;margin:0;font:600 14px/1.4 Inter,-apple-system,BlinkMacSystemFont,sans-serif;color:#111}
.npcwoods-closure-banner__text a{color:#111;text-decoration:underline;text-underline-offset:2px;font-weight:700}
.npcwoods-closure-banner__dismiss{flex:0 0 auto;appearance:none;-webkit-appearance:none;border:0;background:transparent;color:#111;width:44px;height:44px;margin:-6px -8px -6px 0;padding:0;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;border-radius:8px}
.npcwoods-closure-banner__dismiss span{font-size:22px;line-height:1;font-weight:700}
.npcwoods-closure-banner__dismiss:hover{background:rgba(0,0,0,0.08)}
.npcwoods-closure-banner__dismiss:focus-visible{outline:2px solid #111;outline-offset:2px}
@media (max-width:375px){
.npcwoods-closure-banner__inner{padding:8px 8px 8px 12px;gap:4px}
.npcwoods-closure-banner__text{font-size:13px}
}
</style>
<script id="npcwoods-closure-banner-js">
(function(){
  var start=Date.parse("2026-12-23T00:00:00-05:00");
  var end=Date.parse("2026-12-26T00:00:00-05:00");
  var force=false;
  try{force=/(?:^|[?&])npcwoods_closure_preview=1(?:&|$)/.test(location.search)}catch(e){}
  var dismissed=false;
  try{dismissed=sessionStorage.getItem("npcwoods-closure-banner-2026")==="1"}catch(e){}
  var active=force||(Date.now()>=start&&Date.now()<end);
  var root=document.documentElement;
  if(active&&!dismissed)root.classList.add("npcwoods-closed-xmas");
  else root.classList.remove("npcwoods-closed-xmas");
  document.addEventListener("click",function(ev){
    var t=ev.target;
    if(!t||!t.closest)return;
    if(!t.closest("[data-npcwoods-closure-dismiss]"))return;
    ev.preventDefault();
    try{sessionStorage.setItem("npcwoods-closure-banner-2026","1")}catch(e){}
    root.classList.remove("npcwoods-closed-xmas");
  });
})();
</script>
<!-- NPCWOODS_CLOSURE_HEAD_END -->
HTML;
}

function npcwoods_closure_banner_markup() {
	return <<<'HTML'
<!-- NPCWOODS_CLOSURE_BODY_START -->
<div class="npcwoods-closure-banner" role="region" aria-label="Holiday closing notice">
  <div class="npcwoods-closure-banner__inner">
    <p class="npcwoods-closure-banner__text">Closed Christmas Eve and Christmas Day. Back Dec 26. If it's an emergency, <a href="tel:911">call 911</a>.</p>
    <button type="button" class="npcwoods-closure-banner__dismiss" data-npcwoods-closure-dismiss aria-label="Dismiss holiday closing notice"><span aria-hidden="true">&times;</span></button>
  </div>
</div>
<!-- NPCWOODS_CLOSURE_BODY_END -->
HTML;
}

function npcwoods_closure_banner_inject_html( $html ) {
	if ( ! is_string( $html ) || $html === '' ) {
		return $html;
	}
	if ( strpos( $html, 'npcwoods-closure-banner' ) !== false ) {
		return $html;
	}
	if ( ! preg_match( '/<html[\s>]/i', $html ) || ! preg_match( '/<head[\s>]/i', $html ) ) {
		return $html;
	}

	$head = npcwoods_closure_banner_head_assets();
	$body = npcwoods_closure_banner_markup();

	if ( npcwoods_closure_banner_window_active() ) {
		$html = preg_replace_callback(
			'/<html(\s[^>]*)?>/i',
			static function ( $m ) {
				$tag = $m[0];
				if ( preg_match( '/\sclass=(["\'])(.*?)\1/i', $tag, $cm ) ) {
					$classes = trim( $cm[2] . ' npcwoods-closed-xmas' );
					$tag     = preg_replace(
						'/\sclass=(["\'])(.*?)\1/i',
						' class=' . $cm[1] . $classes . $cm[1],
						$tag,
						1
					);
				} else {
					$tag = preg_replace( '/^<html/i', '<html class="npcwoods-closed-xmas"', $tag, 1 );
				}
				return $tag;
			},
			$html,
			1
		);
	}

	if ( preg_match( '/<\/head>/i', $html ) ) {
		$html = preg_replace( '/<\/head>/i', $head . '</head>', $html, 1 );
	} elseif ( preg_match( '/<body(\s[^>]*)?>/i', $html ) ) {
		// Homepage template historically has no </head>; place assets before <body>.
		$html = preg_replace( '/<body(\s[^>]*)?>/i', $head . '$0', $html, 1 );
	}

	if ( preg_match( '/<a\b[^>]*\bclass=("[^"]*\bskip-link\b[^"]*"|\'[^\']*\bskip-link\b[^\']*\')[^>]*>.*?<\/a>/is', $html, $skip, PREG_OFFSET_CAPTURE ) ) {
		$at   = $skip[0][1] + strlen( $skip[0][0] );
		$html = substr( $html, 0, $at ) . $body . substr( $html, $at );
	} elseif ( preg_match( '/<body(\s[^>]*)?>/i', $html ) ) {
		$html = preg_replace( '/<body(\s[^>]*)?>/i', '$0' . $body, $html, 1 );
	}

	return $html;
}

function npcwoods_closure_banner_should_buffer() {
	if ( is_admin() ) {
		return false;
	}
	if ( function_exists( 'wp_doing_ajax' ) && wp_doing_ajax() ) {
		return false;
	}
	if ( function_exists( 'wp_doing_cron' ) && wp_doing_cron() ) {
		return false;
	}
	if ( defined( 'REST_REQUEST' ) && REST_REQUEST ) {
		return false;
	}
	if ( defined( 'WP_CLI' ) && WP_CLI ) {
		return false;
	}
	if ( function_exists( 'is_feed' ) && is_feed() ) {
		return false;
	}
	if ( function_exists( 'is_robots' ) && is_robots() ) {
		return false;
	}
	$uri  = isset( $_SERVER['REQUEST_URI'] ) ? (string) $_SERVER['REQUEST_URI'] : '';
	$path = (string) parse_url( $uri, PHP_URL_PATH );
	if ( preg_match( '#/(wp-admin|wp-login\.php|xmlrpc\.php|wp-cron\.php)(/|$)#', $path ) ) {
		return false;
	}
	return true;
}

function npcwoods_closure_banner_buffer_callback( $html ) {
	return npcwoods_closure_banner_inject_html( $html );
}

function npcwoods_closure_banner_start_buffer() {
	if ( ! npcwoods_closure_banner_should_buffer() ) {
		return;
	}
	if ( headers_sent() ) {
		return;
	}
	ob_start( 'npcwoods_closure_banner_buffer_callback' );
}

add_action( 'template_redirect', 'npcwoods_closure_banner_start_buffer', 0 );
