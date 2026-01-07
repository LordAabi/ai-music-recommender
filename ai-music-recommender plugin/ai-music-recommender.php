<?php
/*
Plugin Name: AI Music Recommender
Description: Fetches music recommendations from a Flask backend and displays them via shortcodes.
Version: 1.0.0
Author: Abdullah
*/

if (!defined('ABSPATH')) {
    exit; // Prevent direct access
}

// Base API URL (Flask backend)
define('AMR_API_BASE', 'http://127.0.0.1:5000');

/**
 * Helper: Fetch data from Flask API
 */
function amr_fetch_api($endpoint, $params = array()) {
    $url = add_query_arg($params, AMR_API_BASE . $endpoint);

    $response = wp_remote_get($url, array('timeout' => 10));
    if (is_wp_error($response)) {
        return array('error' => 'Network error contacting API');
    }

    $body = wp_remote_retrieve_body($response);
    $data = json_decode($body, true);

    if ($data === null) {
        return array('error' => 'Invalid JSON received from API');
    }

    return $data;
}

/**
 * Enqueue CSS styling
 */
function amr_enqueue_styles() {
    wp_register_style('amr-styles', false);
    wp_enqueue_style('amr-styles');
    $custom_css = "
        .amr-results { margin: 1rem 0; font-family: system-ui, sans-serif; background-color: rgba(42,42,42,0.6); backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px); padding: 1rem; border-radius: 10px; color: #fff; }
        .amr-header { font-weight: bold; margin-bottom: 0.5rem; color: #ff007f; }
        .amr-list { list-style: none; padding: 0; margin: 0; }
        .amr-item { padding: 0.5rem 0; border-bottom: 1px solid rgba(255,255,255,0.2); }
        .amr-item:last-child { border-bottom: none; }
        .amr-score { color: #ccc; font-size: 0.9em; margin-left: 0.25rem; }
        .amr-error { color: #ff4d4d; font-weight: bold; background: rgba(255,0,127,0.1); padding: 0.75rem; border-radius: 8px; }
        .amr-search-form { margin: 1rem 0; display: flex; gap: 10px; }
        .amr-search-input { flex: 1; background-color: rgba(255,255,255,0.15); backdrop-filter: blur(8px); border: 1px solid rgba(255,255,255,0.3); color: #fff; padding: 20px; border-radius: 35px; }
        .amr-search-button { background: linear-gradient(135deg, #6a0dad, #ff007f); border: none; padding: 20px 35px; border-radius: 35px; cursor: pointer; display: flex; align-items: center; justify-content: center; transition: box-shadow 0.2s ease; }
        .amr-search-button:hover { box-shadow: 0 0 10px #ff007f; }
        .amr-search-button svg { width: 20px; height: 20px; }
    ";
    wp_add_inline_style('amr-styles', $custom_css);
}
add_action('wp_enqueue_scripts', 'amr_enqueue_styles');

/**
 * Shortcode: [recommend song="Memories" n="5"]
 */
function amr_shortcode_recommend($atts, $content = null) {
    $atts = shortcode_atts(array(
        'song' => '',
        'n'    => 5
    ), $atts);

    $song = trim(sanitize_text_field($atts['song']));
    $n    = max(1, intval($atts['n']));

    if (empty($song)) {
        return '<div class="amr-results"><div class="amr-header">Error</div><p class="amr-error">Please provide a song name: [recommend song="Memories" n="5"]</p></div>';
    }

    $data = amr_fetch_api('/recommend', array('song' => $song, 'n' => $n));
    if (isset($data['error'])) {
        return '<div class="amr-results"><div class="amr-header">Error</div><p class="amr-error">API error: ' . esc_html($data['error']) . '</p></div>';
    }

    if (empty($data['recommendations'])) {
        return '<div class="amr-results"><div class="amr-header">Error</div><p class="amr-error">No recommendations found for ' . esc_html($song) . '.</p></div>';
    }

    $seen = array(); // track duplicates
    $html  = '<div class="amr-results">';
    $html .= '<div class="amr-header">Recommendations for ' . esc_html($song) . '</div>';
    $html .= '<ul class="amr-list">';
    foreach ($data['recommendations'] as $rec) {
        $name   = $rec['track_name'] ?? 'Unknown';
        $artist = $rec['track_artist'] ?? 'Unknown';

        if (strtolower($name) === strtolower($song) || in_array(strtolower($name), $seen)) {
            continue;
        }
        $seen[] = strtolower($name);

        $score  = $rec['similarity_score'] ?? null;
        $html .= '<li class="amr-item"><strong>' . esc_html($name) . '</strong> — ' . esc_html($artist);
        if ($score !== null) {
            $html .= '<span class="amr-score">(similarity: ' . esc_html($score) . ')</span>';
        }
        $html .= '</li>';
    }
    if (!empty($content)) {
        $html .= '<p class="amr-note">' . esc_html($content) . '</p>';
    }
    $html .= '</ul></div>';

    return $html;
}
add_shortcode('recommend', 'amr_shortcode_recommend');

/**
 * Shortcode: [search q="Memories" n="5"]
 */
function amr_shortcode_search($atts, $content = null) {
    $atts = shortcode_atts(array(
        'q' => '',
        'n' => 5
    ), $atts);

    $query = trim(sanitize_text_field($atts['q']));
    $n     = max(1, intval($atts['n']));

    if (empty($query)) {
        return '<div class="amr-results"><div class="amr-header">Error</div><p class="amr-error">Please provide a query: [search q="Memories" n="5"]</p></div>';
    }

    $data = amr_fetch_api('/search', array('q' => $query, 'n' => $n));
    if (isset($data['error'])) {
        return '<div class="amr-results"><div class="amr-header">Error</div><p class="amr-error">No matches found for ' . esc_html($query) . '.</p></div>';
    }

    $seen = array(); // track duplicates
    $html  = '<div class="amr-results">';
    $html .= '<div class="amr-header">Search results for "' . esc_html($query) . '"</div>';

    if (!empty($data['selected_song'])) {
        $html .= '<p>Selected: <strong>' . esc_html($data['selected_song']['name']) . '</strong> — ' . esc_html($data['selected_song']['artist']) . '</p>';
    }

    if (!empty($data['other_matches'])) {
        $html .= '<p>Other matches:</p><ul class="amr-list">';
        foreach ($data['other_matches'] as $m) {
            $html .= '<li class="amr-item">' . esc_html($m['track_name']) . ' — ' . esc_html($m['track_artist']) . '</li>';
        }
        $html .= '</ul>';
    }

    if (!empty($data['recommendations'])) {
        $html .= '<div class="amr-header">Recommendations</div><ul class="amr-list">';
        foreach ($data['recommendations'] as $rec) {
            $name   = $rec['track_name'] ?? 'Unknown';
            $artist = $rec['track_artist'] ?? 'Unknown';

            if (strtolower($name) === strtolower($query) || in_array(strtolower($name), $seen)) {
                continue;
            }
            $seen[] = strtolower($name);

            $score  = $rec['similarity_score'] ?? null;
            $html .= '<li class="amr-item"><strong>' . esc_html($name) . '</strong> — ' . esc_html($artist);
            if ($score !== null) {
                $html .= '<span class="amr-score">(similarity: ' . esc_html($score) . ')</span>';
            }
                        $html .= '</li>';
        }
        $html .= '</ul>';
    }

    if (!empty($content)) {
        $html .= '<p class="amr-note">' . esc_html($content) . '</p>';
    }

    $html .= '</div>';
    return $html;
}
add_shortcode('search', 'amr_shortcode_search');

/**
 * Shortcode: [amr_searchbar]
 */
function amr_shortcode_searchbar() {
    ob_start();
    ?>
    <form method="get" action="" class="amr-search-form">
        <input type="text" name="amr_song" placeholder="Enter a song..." class="amr-search-input" />
        <button type="submit" class="amr-search-button">
            <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" fill="white" viewBox="0 0 24 24">
                <path d="M10 2a8 8 0 105.293 14.293l4.707 4.707 1.414-1.414-4.707-4.707A8 8 0 0010 2zm0 2a6 6 0 110 12A6 6 0 0110 4z"/>
            </svg>
        </button>
    </form>
    <?php
    if (!empty($_GET['amr_song'])) {
        echo do_shortcode('[recommend song="' . esc_attr($_GET['amr_song']) . '" n="5"]');
    }
    return ob_get_clean();
}
add_shortcode('amr_searchbar', 'amr_shortcode_searchbar');