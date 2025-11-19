<?php
/**
 * PHP 8.x Compatibility Checker for WooCommerce
 * Identifies potential PHP compatibility issues in your setup
 *
 * USAGE: Upload to WordPress root and access via browser
 * DELETE after use!
 */

// Load WordPress
require_once('wp-load.php');

// Security check
if (!current_user_can('manage_options')) {
    die('Access denied. Administrator privileges required.');
}

echo "<h1>PHP 8.x Compatibility Report</h1>";
echo "<style>
    body { font-family: monospace; padding: 20px; background: #f5f5f5; }
    .error { color: red; font-weight: bold; }
    .success { color: green; font-weight: bold; }
    .warning { color: orange; font-weight: bold; }
    .info { background: #e7f3fe; padding: 15px; margin: 15px 0; border-left: 4px solid #2196F3; }
    .critical { background: #ffebee; padding: 15px; margin: 15px 0; border-left: 4px solid #f44336; }
    table { border-collapse: collapse; width: 100%; margin: 20px 0; background: white; }
    th, td { border: 1px solid #ddd; padding: 12px; text-align: left; }
    th { background-color: #4CAF50; color: white; }
    .section { background: white; padding: 20px; margin: 20px 0; border-radius: 5px; }
</style>";

$issues = [];
$warnings = [];
$all_clear = true;

// 1. PHP Version Check
echo "<div class='section'>";
echo "<h2>PHP Environment</h2>";
$php_version = phpversion();
$php_major = (int)explode('.', $php_version)[0];
$php_minor = (int)explode('.', $php_version)[1];

echo "<table>";
echo "<tr><th>Property</th><th>Value</th><th>Status</th></tr>";
echo "<tr><td>PHP Version</td><td><strong>{$php_version}</strong></td>";

if ($php_major >= 8) {
    echo "<td class='warning'>⚠ PHP 8.x - Requires plugin compatibility checks</td>";
    $warnings[] = "Running PHP {$php_version} - ensure all plugins are PHP 8 compatible";
} else {
    echo "<td class='success'>✓ PHP 7.x</td>";
}
echo "</tr>";

echo "<tr><td>WooCommerce Version</td><td>" . (defined('WC_VERSION') ? WC_VERSION : 'Not detected') . "</td>";
if (defined('WC_VERSION')) {
    $wc_version = WC_VERSION;
    if (version_compare($wc_version, '5.0', '<') && $php_major >= 8) {
        echo "<td class='error'>✗ WooCommerce {$wc_version} may not be PHP 8 compatible</td>";
        $issues[] = "WooCommerce version {$wc_version} may need updating for PHP 8.x";
        $all_clear = false;
    } else {
        echo "<td class='success'>✓ Compatible</td>";
    }
} else {
    echo "<td class='error'>✗ Not found</td>";
}
echo "</tr>";

echo "<tr><td>WordPress Version</td><td>" . get_bloginfo('version') . "</td>";
$wp_version = get_bloginfo('version');
if (version_compare($wp_version, '5.9', '<') && $php_major >= 8) {
    echo "<td class='warning'>⚠ Consider updating WordPress for better PHP 8 support</td>";
    $warnings[] = "WordPress {$wp_version} - consider updating";
} else {
    echo "<td class='success'>✓ OK</td>";
}
echo "</tr>";
echo "</table>";
echo "</div>";

// 2. Check for deprecated functions/features
echo "<div class='section'>";
echo "<h2>PHP 8.x Specific Issues</h2>";

echo "<h3>Common PHP 8.x Breaking Changes:</h3>";
echo "<table>";
echo "<tr><th>Issue Type</th><th>Description</th><th>Impact</th></tr>";

$php8_issues = [
    'Null to non-nullable parameters' => [
        'desc' => 'Functions expecting non-null values receiving null',
        'impact' => 'HIGH - Causes fatal errors like your cart issue',
        'severity' => 'error'
    ],
    'Deprecated curly brace syntax' => [
        'desc' => 'String/array access using {0} instead of [0]',
        'impact' => 'MEDIUM - Deprecation warnings',
        'severity' => 'warning'
    ],
    'create_function() removed' => [
        'desc' => 'create_function() no longer exists',
        'impact' => 'HIGH - Fatal error if used',
        'severity' => 'error'
    ],
    'each() function removed' => [
        'desc' => 'each() function no longer exists',
        'impact' => 'HIGH - Fatal error if used',
        'severity' => 'error'
    ],
    'Stricter type juggling' => [
        'desc' => 'Non-strict comparisons more strict',
        'impact' => 'MEDIUM - Logic errors possible',
        'severity' => 'warning'
    ]
];

foreach ($php8_issues as $issue => $details) {
    $class = $details['severity'];
    echo "<tr>";
    echo "<td class='{$class}'>{$issue}</td>";
    echo "<td>{$details['desc']}</td>";
    echo "<td class='{$class}'>{$details['impact']}</td>";
    echo "</tr>";
}
echo "</table>";
echo "</div>";

// 3. Plugin Compatibility Check
echo "<div class='section'>";
echo "<h2>Plugin Compatibility Analysis</h2>";

$active_plugins = get_option('active_plugins');
$plugin_data = [];

foreach ($active_plugins as $plugin) {
    $plugin_path = WP_PLUGIN_DIR . '/' . $plugin;
    if (file_exists($plugin_path)) {
        $data = get_plugin_data($plugin_path);
        $plugin_data[] = [
            'name' => $data['Name'],
            'version' => $data['Version'],
            'path' => $plugin,
            'requires_php' => $data['RequiresPHP'] ?: 'Not specified'
        ];
    }
}

echo "<table>";
echo "<tr><th>Plugin</th><th>Version</th><th>Requires PHP</th><th>Status</th></tr>";

foreach ($plugin_data as $plugin) {
    echo "<tr>";
    echo "<td>{$plugin['name']}</td>";
    echo "<td>{$plugin['version']}</td>";
    echo "<td>{$plugin['requires_php']}</td>";

    // Highlight WooCommerce-related plugins
    if (stripos($plugin['name'], 'woocommerce') !== false || stripos($plugin['name'], 'stamps') !== false) {
        if ($php_major >= 8) {
            echo "<td class='warning'>⚠ Verify PHP 8.x compatibility</td>";
            $warnings[] = "Check {$plugin['name']} for PHP 8 updates";
        } else {
            echo "<td class='success'>✓ Check for updates</td>";
        }

        // Specific check for Stamps.com plugin
        if (stripos($plugin['name'], 'stamps') !== false) {
            echo "</tr><tr><td colspan='4' class='error'>";
            echo "⚠ <strong>CRITICAL:</strong> Stamps.com plugin is showing in your error logs. Contact vendor for PHP {$php_version} compatible version.";
            echo "</td>";
            $issues[] = "Stamps.com plugin needs update/compatibility check";
            $all_clear = false;
        }
    } else {
        echo "<td>-</td>";
    }
    echo "</tr>";
}
echo "</table>";
echo "</div>";

// 4. Error Log Analysis
echo "<div class='section'>";
echo "<h2>Current Error Patterns</h2>";

echo "<div class='critical'>";
echo "<h3>🚨 Known Issues from Your Error Log:</h3>";
echo "<ul>";
echo "<li><strong>Issue 1:</strong> WooCommerce Cart - 'Call to member function get_tax_class() on null'</li>";
echo "<li><strong>Cause:</strong> Deleted/corrupted products in customer carts</li>";
echo "<li><strong>Fix:</strong> Run the cleanup script to clear cart sessions</li>";
echo "</ul>";

echo "<ul>";
echo "<li><strong>Issue 2:</strong> Stamps.com Plugin - 'Call to member function find_order_by_order_number() on null'</li>";
echo "<li><strong>Cause:</strong> Plugin not compatible with current PHP version or WooCommerce updates</li>";
echo "<li><strong>Fix:</strong> Update plugin or contact vendor</li>";
echo "</ul>";

echo "<ul>";
echo "<li><strong>Issue 3:</strong> Object Cache Pro - Prefetching warnings</li>";
echo "<li><strong>Cause:</strong> Configuration mismatch</li>";
echo "<li><strong>Fix:</strong> Add 'default' group to non-prefetchable groups in Object Cache Pro settings</li>";
echo "</ul>";
echo "</div>";
echo "</div>";

// 5. Configuration Recommendations
echo "<div class='section'>";
echo "<h2>PHP Configuration Recommendations</h2>";

echo "<table>";
echo "<tr><th>Setting</th><th>Current Value</th><th>Recommended</th><th>Status</th></tr>";

$configs = [
    'memory_limit' => ['current' => ini_get('memory_limit'), 'recommended' => '256M'],
    'max_execution_time' => ['current' => ini_get('max_execution_time'), 'recommended' => '300'],
    'post_max_size' => ['current' => ini_get('post_max_size'), 'recommended' => '64M'],
    'upload_max_filesize' => ['current' => ini_get('upload_max_filesize'), 'recommended' => '64M'],
];

foreach ($configs as $setting => $values) {
    echo "<tr>";
    echo "<td>{$setting}</td>";
    echo "<td>{$values['current']}</td>";
    echo "<td>{$values['recommended']}</td>";
    echo "<td class='success'>ℹ Review if needed</td>";
    echo "</tr>";
}
echo "</table>";
echo "</div>";

// 6. Summary and Action Plan
echo "<div class='section'>";
echo "<h2>Summary & Action Plan</h2>";

if ($all_clear && count($warnings) === 0) {
    echo "<p class='success'>✓ No critical compatibility issues detected!</p>";
} else {
    if (count($issues) > 0) {
        echo "<div class='critical'>";
        echo "<h3>🚨 Critical Issues:</h3>";
        echo "<ol>";
        foreach ($issues as $issue) {
            echo "<li class='error'>{$issue}</li>";
        }
        echo "</ol>";
        echo "</div>";
    }

    if (count($warnings) > 0) {
        echo "<div class='info'>";
        echo "<h3>⚠ Warnings:</h3>";
        echo "<ol>";
        foreach ($warnings as $warning) {
            echo "<li class='warning'>{$warning}</li>";
        }
        echo "</ol>";
        echo "</div>";
    }
}

echo "<h3>Recommended Action Steps:</h3>";
echo "<ol>";
echo "<li><strong>Immediate:</strong> Run the cleanup script (woocommerce_cleanup.php) to fix cart issues</li>";
echo "<li><strong>Update WooCommerce:</strong> Ensure you're on latest version compatible with PHP {$php_version}</li>";
echo "<li><strong>Update Stamps.com Plugin:</strong> Contact vendor for PHP {$php_version} compatible version</li>";
echo "<li><strong>Configure Object Cache:</strong> Add 'default' to non-prefetchable groups in Object Cache Pro</li>";
echo "<li><strong>Test Thoroughly:</strong> Test cart, checkout, and order processing after fixes</li>";
echo "<li><strong>Monitor Logs:</strong> Watch error logs for 24-48 hours after fixes</li>";
echo "<li><strong class='error'>DELETE DIAGNOSTIC FILES:</strong> Remove all .php diagnostic files for security</li>";
echo "</ol>";

echo "<h3>Plugin Update Priority:</h3>";
echo "<ul>";
echo "<li>🔴 <strong>HIGH:</strong> WooCommerce, WooCommerce Stamps.com plugin</li>";
echo "<li>🟡 <strong>MEDIUM:</strong> Object Cache Pro, any payment gateway plugins</li>";
echo "<li>🟢 <strong>LOW:</strong> Other WooCommerce extensions</li>";
echo "</ul>";
echo "</div>";

echo "<hr>";
echo "<p><em>Report generated: " . date('Y-m-d H:i:s') . "</em></p>";
?>
