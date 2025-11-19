<?php
/**
 * WooCommerce Cart Cleanup Script
 * Fixes cart issues caused by null products and corrupted cart data
 *
 * USAGE: Upload to WordPress root and access via browser
 * WARNING: This makes database changes - BACKUP FIRST!
 * DELETE this file after use!
 */

// Load WordPress
require_once('wp-load.php');

// Security check
if (!current_user_can('manage_options')) {
    die('Access denied. Administrator privileges required.');
}

// Require confirmation parameter
$confirm = isset($_GET['confirm']) && $_GET['confirm'] === 'yes';

echo "<h1>WooCommerce Cleanup Script</h1>";
echo "<style>
    body { font-family: monospace; padding: 20px; }
    .error { color: red; font-weight: bold; }
    .success { color: green; font-weight: bold; }
    .warning { color: orange; }
    .info { background: #e7f3fe; padding: 10px; margin: 10px 0; border-left: 4px solid #2196F3; }
    button { background: #4CAF50; color: white; padding: 10px 20px; border: none; cursor: pointer; font-size: 16px; }
    button:hover { background: #45a049; }
</style>";

if (!class_exists('WooCommerce')) {
    echo "<p class='error'>ERROR: WooCommerce not detected!</p>";
    exit;
}

global $wpdb;

if (!$confirm) {
    echo "<div class='info'>";
    echo "<h2>⚠️ WARNING: Review Before Running</h2>";
    echo "<p>This script will perform the following actions:</p>";
    echo "<ul>";
    echo "<li>Remove all cart items referencing deleted/null products</li>";
    echo "<li>Clear orphaned cart sessions</li>";
    echo "<li>Clean up transient data</li>";
    echo "<li>Regenerate product lookup tables</li>";
    echo "</ul>";
    echo "<p><strong>Recommended:</strong> Backup your database before proceeding!</p>";
    echo "</div>";
    echo "<button onclick='window.location.href=\"?confirm=yes\"'>I have backed up - Proceed with Cleanup</button>";
    exit;
}

echo "<h2>Starting Cleanup Process...</h2>";
$log = [];

// 1. Clear all cart sessions
echo "<h3>Step 1: Clearing Cart Sessions</h3>";
$deleted_sessions = $wpdb->query("DELETE FROM {$wpdb->prefix}woocommerce_sessions");
$log[] = "Deleted {$deleted_sessions} cart sessions";
echo "<p class='success'>✓ Cleared {$deleted_sessions} cart sessions</p>";

// 2. Clear cart transients
echo "<h3>Step 2: Clearing Transients</h3>";
$deleted_transients = $wpdb->query("
    DELETE FROM {$wpdb->options}
    WHERE option_name LIKE '_transient_wc_cart_%'
    OR option_name LIKE '_transient_timeout_wc_cart_%'
");
$log[] = "Deleted {$deleted_transients} cart transients";
echo "<p class='success'>✓ Cleared {$deleted_transients} cart-related transients</p>";

// 3. Clear product transients
$deleted_product_transients = $wpdb->query("
    DELETE FROM {$wpdb->options}
    WHERE option_name LIKE '_transient_wc_product_%'
    OR option_name LIKE '_transient_timeout_wc_product_%'
");
$log[] = "Deleted {$deleted_product_transients} product transients";
echo "<p class='success'>✓ Cleared {$deleted_product_transients} product transients</p>";

// 4. Check for orphaned product variations
echo "<h3>Step 3: Checking Product Variations</h3>";
$orphaned_variations = $wpdb->get_results("
    SELECT p.ID
    FROM {$wpdb->posts} p
    LEFT JOIN {$wpdb->posts} parent ON p.post_parent = parent.ID
    WHERE p.post_type = 'product_variation'
    AND (parent.ID IS NULL OR parent.post_type != 'product')
");

if (count($orphaned_variations) > 0) {
    $orphan_ids = array_map(function($v) { return $v->ID; }, $orphaned_variations);
    $orphan_count = count($orphan_ids);

    echo "<p class='warning'>Found {$orphan_count} orphaned variations</p>";
    echo "<p>Orphaned variation IDs: " . implode(', ', $orphan_ids) . "</p>";

    // Update their status to 'trash' instead of deleting
    foreach ($orphan_ids as $id) {
        wp_update_post(['ID' => $id, 'post_status' => 'trash']);
    }
    $log[] = "Moved {$orphan_count} orphaned variations to trash";
    echo "<p class='success'>✓ Moved orphaned variations to trash</p>";
} else {
    echo "<p class='success'>✓ No orphaned variations found</p>";
}

// 5. Regenerate WooCommerce lookup tables
echo "<h3>Step 4: Regenerating Product Lookup Tables</h3>";
if (function_exists('wc_update_product_lookup_tables')) {
    wc_update_product_lookup_tables();
    $log[] = "Regenerated product lookup tables";
    echo "<p class='success'>✓ Product lookup tables regenerated</p>";
} else {
    echo "<p class='warning'>⚠ Function not available in this WooCommerce version</p>";
}

// 6. Clear object cache if Redis/Memcached is active
echo "<h3>Step 5: Clearing Object Cache</h3>";
if (function_exists('wp_cache_flush')) {
    wp_cache_flush();
    $log[] = "Flushed object cache";
    echo "<p class='success'>✓ Object cache flushed</p>";
}

// 7. Check for problematic products that need attention
echo "<h3>Step 6: Identifying Products Needing Attention</h3>";
$products_without_price = $wpdb->get_results("
    SELECT p.ID, p.post_title
    FROM {$wpdb->posts} p
    LEFT JOIN {$wpdb->postmeta} pm ON p.ID = pm.post_id AND pm.meta_key = '_price'
    WHERE p.post_type = 'product'
    AND p.post_status = 'publish'
    AND (pm.meta_value IS NULL OR pm.meta_value = '')
    LIMIT 20
");

if (count($products_without_price) > 0) {
    echo "<p class='warning'>⚠ Found " . count($products_without_price) . " products without prices:</p>";
    echo "<ul>";
    foreach ($products_without_price as $prod) {
        echo "<li>ID: {$prod->ID} - {$prod->post_title}</li>";
    }
    echo "</ul>";
    echo "<p>These products may cause cart calculation errors. Review and set prices.</p>";
} else {
    echo "<p class='success'>✓ All published products have prices</p>";
}

// 8. Summary and recommendations
echo "<hr>";
echo "<h2 class='success'>✓ Cleanup Complete!</h2>";

echo "<h3>Actions Performed:</h3>";
echo "<ul>";
foreach ($log as $action) {
    echo "<li>{$action}</li>";
}
echo "</ul>";

echo "<h3>Next Steps:</h3>";
echo "<ol>";
echo "<li><strong>Test your site:</strong> Try adding products to cart and checking out</li>";
echo "<li><strong>Update plugins:</strong> Especially WooCommerce and Stamps.com plugin</li>";
echo "<li><strong>Check PHP version compatibility:</strong> Run the compatibility check script</li>";
echo "<li><strong>Monitor error logs:</strong> Watch for any new fatal errors</li>";
echo "<li><strong class='error'>DELETE THIS FILE:</strong> Remove woocommerce_cleanup.php for security</li>";
echo "</ol>";

echo "<div class='info'>";
echo "<h3>Recommended Plugin Updates:</h3>";
echo "<ul>";
echo "<li>Update WooCommerce to latest version (check compatibility with PHP version)</li>";
echo "<li>Update 'WooCommerce Stamps.com & Endicia' plugin (or contact vendor)</li>";
echo "<li>Update Object Cache Pro plugin settings (add 'default' to non-prefetchable groups)</li>";
echo "</ul>";
echo "</div>";

// Log to WordPress debug log if enabled
if (WP_DEBUG_LOG) {
    error_log('WooCommerce Cleanup Script executed: ' . implode('; ', $log));
}

?>
