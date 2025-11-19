<?php
/**
 * WooCommerce Cart Diagnostic Script
 * This script identifies problematic cart items and products causing null errors
 *
 * USAGE: Upload to your WordPress root directory and access via browser
 * WARNING: This outputs sensitive data - DELETE after use!
 */

// Load WordPress
require_once('wp-load.php');

// Security check - only run for administrators
if (!current_user_can('manage_options')) {
    die('Access denied. Administrator privileges required.');
}

echo "<h1>WooCommerce Diagnostic Report</h1>";
echo "<style>
    body { font-family: monospace; padding: 20px; }
    .error { color: red; font-weight: bold; }
    .success { color: green; }
    .warning { color: orange; }
    table { border-collapse: collapse; width: 100%; margin: 20px 0; }
    th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
    th { background-color: #4CAF50; color: white; }
</style>";

// Check PHP version
echo "<h2>PHP Environment</h2>";
echo "<p>PHP Version: <strong>" . phpversion() . "</strong></p>";
echo "<p>WooCommerce Version: <strong>" . (defined('WC_VERSION') ? WC_VERSION : 'Not detected') . "</strong></p>";
echo "<p>WordPress Version: <strong>" . get_bloginfo('version') . "</strong></p>";

// Check for WooCommerce
if (!class_exists('WooCommerce')) {
    echo "<p class='error'>ERROR: WooCommerce not detected!</p>";
    exit;
}

// 1. Check all cart sessions for problematic items
echo "<h2>Cart Session Analysis</h2>";
global $wpdb;

$sessions = $wpdb->get_results("
    SELECT * FROM {$wpdb->prefix}woocommerce_sessions
    WHERE session_value LIKE '%cart%'
");

echo "<p>Found " . count($sessions) . " active cart sessions</p>";

$problematic_carts = 0;
$problematic_products = [];

foreach ($sessions as $session) {
    $session_data = maybe_unserialize($session->session_value);

    if (is_array($session_data) && isset($session_data['cart'])) {
        $cart_data = maybe_unserialize($session_data['cart']);

        if (is_array($cart_data)) {
            foreach ($cart_data as $cart_item_key => $cart_item) {
                $product_id = isset($cart_item['product_id']) ? $cart_item['product_id'] : 0;
                $variation_id = isset($cart_item['variation_id']) ? $cart_item['variation_id'] : 0;

                // Check if product exists
                $check_id = $variation_id ? $variation_id : $product_id;
                $product = wc_get_product($check_id);

                if (!$product || is_null($product)) {
                    $problematic_carts++;
                    $problematic_products[] = [
                        'session_key' => $session->session_key,
                        'product_id' => $product_id,
                        'variation_id' => $variation_id,
                        'cart_item_key' => $cart_item_key
                    ];
                }
            }
        }
    }
}

if ($problematic_carts > 0) {
    echo "<p class='error'>Found {$problematic_carts} cart(s) with missing/null products!</p>";
    echo "<table>";
    echo "<tr><th>Session Key</th><th>Product ID</th><th>Variation ID</th><th>Issue</th></tr>";
    foreach ($problematic_products as $item) {
        echo "<tr>";
        echo "<td>" . substr($item['session_key'], 0, 20) . "...</td>";
        echo "<td>" . $item['product_id'] . "</td>";
        echo "<td>" . ($item['variation_id'] ?: 'N/A') . "</td>";
        echo "<td class='error'>Product is NULL or deleted</td>";
        echo "</tr>";
    }
    echo "</table>";
} else {
    echo "<p class='success'>No problematic cart items found in sessions.</p>";
}

// 2. Check for products with missing data
echo "<h2>Product Integrity Check</h2>";

$products = $wpdb->get_results("
    SELECT p.ID, p.post_title, p.post_status, pm.meta_value as product_type
    FROM {$wpdb->posts} p
    LEFT JOIN {$wpdb->postmeta} pm ON p.ID = pm.post_id AND pm.meta_key = '_product_type'
    WHERE p.post_type IN ('product', 'product_variation')
    AND p.post_status IN ('publish', 'draft', 'pending')
");

$products_missing_type = 0;
$products_missing_price = 0;

foreach ($products as $product) {
    $prod_obj = wc_get_product($product->ID);

    if (!$prod_obj) {
        $products_missing_type++;
        continue;
    }

    // Check tax class method exists
    if (!method_exists($prod_obj, 'get_tax_class')) {
        echo "<p class='error'>Product ID {$product->ID} missing get_tax_class() method!</p>";
    }

    // Check for price issues
    if (is_null($prod_obj->get_price())) {
        $products_missing_price++;
    }
}

echo "<p>Total products checked: " . count($products) . "</p>";
if ($products_missing_type > 0) {
    echo "<p class='warning'>Products that failed to load: {$products_missing_type}</p>";
}
if ($products_missing_price > 0) {
    echo "<p class='warning'>Products with NULL prices: {$products_missing_price}</p>";
}

// 3. Check for plugin compatibility
echo "<h2>Plugin Compatibility</h2>";

$active_plugins = get_option('active_plugins');
$wc_plugins = [];

foreach ($active_plugins as $plugin) {
    if (strpos($plugin, 'woocommerce') !== false || strpos($plugin, 'stamps') !== false) {
        $wc_plugins[] = $plugin;
    }
}

echo "<table>";
echo "<tr><th>Plugin</th><th>Status</th></tr>";
foreach ($wc_plugins as $plugin) {
    echo "<tr><td>{$plugin}</td><td class='warning'>Check for PHP 8.x compatibility</td></tr>";
}
echo "</table>";

// 4. Memory and Error Log Check
echo "<h2>PHP Configuration</h2>";
echo "<table>";
echo "<tr><th>Setting</th><th>Value</th></tr>";
echo "<tr><td>memory_limit</td><td>" . ini_get('memory_limit') . "</td></tr>";
echo "<tr><td>max_execution_time</td><td>" . ini_get('max_execution_time') . "</td></tr>";
echo "<tr><td>display_errors</td><td>" . ini_get('display_errors') . "</td></tr>";
echo "<tr><td>error_reporting</td><td>" . ini_get('error_reporting') . "</td></tr>";
echo "</table>";

echo "<hr>";
echo "<p><strong>Next Steps:</strong></p>";
echo "<ol>";
echo "<li>Review the problematic items above</li>";
echo "<li>Use the cleanup script to fix cart issues</li>";
echo "<li>Update WooCommerce and all plugins to latest versions</li>";
echo "<li>DELETE this diagnostic file after use for security</li>";
echo "</ol>";

?>
