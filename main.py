"""
OSRS Wiki Desktop App
A lightweight desktop application for browsing the Old School RuneScape Wiki
using pywebview (non-Chromium based) with built-in ad blocking.
"""

import webview
import re
from urllib.parse import urlparse


class AdBlocker:
    """Ad blocker implementation using URL filtering and content blocking."""
    
    # Common ad domains and patterns
    AD_DOMAINS = [
        'doubleclick.net',
        'googleadservices.com',
        'googlesyndication.com',
        'google-analytics.com',
        'adsafeprotected.com',
        'advertising.com',
        'adnxs.com',
        'amazon-adsystem.com',
        'adform.net',
        'adtechus.com',
        'criteo.com',
        'scorecardresearch.com',
        'quantserve.com',
        'outbrain.com',
        'taboola.com',
        'adsrvr.org',
    ]
    
    # Ad-related URL patterns
    AD_PATTERNS = [
        r'/ads?/',
        r'/advertising/',
        r'/banner',
        r'/popup',
        r'/tracking',
        r'/analytics',
        r'/pixel',
        r'/beacon',
    ]
    
    def __init__(self):
        self.blocked_count = 0
    
    def should_block_url(self, url):
        """Check if a URL should be blocked."""
        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower()
            path = parsed.path.lower()
            
            # Check against ad domains
            for ad_domain in self.AD_DOMAINS:
                if ad_domain in domain:
                    self.blocked_count += 1
                    return True
            
            # Check against ad patterns
            for pattern in self.AD_PATTERNS:
                if re.search(pattern, path):
                    self.blocked_count += 1
                    return True
            
            return False
        except Exception:
            return False
    
    def get_blocking_script(self):
        """Return JavaScript code to block ads in the page."""
        return """
        (function() {
            console.log('=== AD BLOCKER INITIALIZED ===');
            
            // Block common ad selectors including sidebar ads
            const adSelectors = [
                'iframe[src*="doubleclick"]',
                'iframe[src*="googlesyndication"]',
                'iframe[src*="googleadservices"]',
                'iframe[src*="/ads"]',
                '.adsbygoogle',
                '[class*="ad-container"]',
                '[class*="ad-wrapper"]',
                '[id*="google_ads"]',
                '[id*="ad-container"]',
                '[class*="advertisement"]',
                '[id*="advertisement"]',
                '[class*="ad-banner"]',
                '[id*="ad-banner"]',
                '[class*="sponsored"]',
                '[id*="sponsored"]',
                // Sidebar specific selectors
                'aside[class*="ad"]',
                'aside[class*="advertisement"]',
                'div[class*="sidebar"][class*="ad"]',
                'div[id*="sidebar"][class*="ad"]',
                'nav[class*="ad"]',
                // Common ad iframe patterns
                'iframe[width="300"]',
                'iframe[width="250"]',
                'iframe[width="160"]',
                'iframe[height="250"]',
                'iframe[height="600"]',
            ];
            
            function removeAds() {
                let removed = 0;
                
                // Helper to check if element is a legitimate wiki element (not an ad)
                function isLegitimateElement(el) {
                    const id = (el.id || '').toLowerCase();
                    const classes = (el.className || '').toLowerCase();
                    const text = (el.textContent || '').toLowerCase();
                    
                    // Don't remove search, navigation, or wiki content
                    if (id.includes('search') || classes.includes('search') ||
                        id.includes('navigation') || classes.includes('navigation') ||
                        id.includes('mw-') || classes.includes('mw-') ||
                        id.includes('vector-') || classes.includes('vector-') ||
                        id.includes('wiki') || classes.includes('wiki') ||
                        text.includes('search') || text.includes('navigation')) {
                        return true;
                    }
                    return false;
                }
                
                // Carefully remove iframes in sidebars - only if they're from ad domains
                const sidebars = document.querySelectorAll('aside, nav, [class*="sidebar"], [id*="sidebar"]');
                sidebars.forEach(sidebar => {
                    if (sidebar && !isLegitimateElement(sidebar)) {
                        const iframes = sidebar.querySelectorAll('iframe');
                        iframes.forEach(iframe => {
                            // Only remove iframes from known ad domains
                            const src = (iframe.src || '').toLowerCase();
                            if (src.includes('doubleclick') || 
                                src.includes('googlesyndication') ||
                                src.includes('googleadservices') ||
                                src.includes('google-analytics') ||
                                src.includes('/ads') ||
                                src.includes('advertising')) {
                                iframe.style.display = 'none';
                                iframe.remove();
                                removed++;
                            }
                        });
                        
                        // Only remove elements with explicit ad-related classes/ids, but not legitimate ones
                        sidebar.querySelectorAll('[class*="advertisement"], [id*="advertisement"], [class*="sponsored"], [id*="sponsored"], [class*="ad-container"], [id*="ad-container"], [class*="ad-wrapper"], [id*="ad-wrapper"]').forEach(el => {
                            if (!isLegitimateElement(el)) {
                                el.style.display = 'none';
                                el.remove();
                                removed++;
                            }
                        });
                    }
                });
                
                // Remove standalone ad containers (but not legitimate elements)
                document.querySelectorAll('[class*="ad-container"], [id*="ad-container"], [class*="ad-wrapper"], [id*="ad-wrapper"]').forEach(el => {
                    if (!isLegitimateElement(el)) {
                        el.style.display = 'none';
                        el.remove();
                        removed++;
                    }
                });
                
                // Then remove other ad elements
                adSelectors.forEach(selector => {
                    try {
                        document.querySelectorAll(selector).forEach(el => {
                            const rect = el.getBoundingClientRect();
                            // Remove iframes and small ad containers
                            if (el.tagName === 'IFRAME' || (rect.width < 500 && rect.height < 400)) {
                                el.style.display = 'none';
                                el.remove();
                                removed++;
                            }
                        });
                    } catch(e) {
                        // Silently ignore errors
                    }
                });
                
                // Block known ad scripts
                document.querySelectorAll('script').forEach(script => {
                    if (script.src) {
                        const src = script.src.toLowerCase();
                        if (src.includes('doubleclick') || 
                            src.includes('googlesyndication') ||
                            src.includes('google-analytics') ||
                            src.includes('/ads') ||
                            src.includes('advertising')) {
                            script.remove();
                            removed++;
                        }
                    }
                });
                
                if (removed > 0) {
                    console.log('✓ Removed ' + removed + ' ad elements');
                }
            }
            
            // Run on page load
            function initAdBlocker() {
                removeAds();
                
                // Run more frequently to catch dynamically loaded ads
                setInterval(removeAds, 2000);
                
                // Observe DOM changes
                if (document.body) {
                    const observer = new MutationObserver(function(mutations) {
                        removeAds();
                    });
                    observer.observe(document.body, {
                        childList: true,
                        subtree: true
                    });
                }
            }
            
            if (document.readyState === 'loading') {
                document.addEventListener('DOMContentLoaded', initAdBlocker);
            } else {
                initAdBlocker();
            }
        })();
        """
    
    def get_navigation_script(self):
        """Return JavaScript code to add simple navigation buttons."""
        return """
        (function() {
            if (document.getElementById('osrs-wiki-nav-bar')) {
                return;
            }
            
            const navBar = document.createElement('div');
            navBar.id = 'osrs-wiki-nav-bar';
            navBar.style.cssText = `
                position: fixed;
                top: 5px;
                right: 5px;
                display: flex;
                gap: 5px;
                z-index: 10000;
                opacity: 0.7;
            `;
            navBar.onmouseenter = function() { this.style.opacity = '1'; };
            navBar.onmouseleave = function() { this.style.opacity = '0.7'; };
            
            function createBtn(text, action) {
                const btn = document.createElement('button');
                btn.textContent = text;
                btn.style.cssText = `
                    padding: 4px 8px;
                    background: rgba(0,0,0,0.6);
                    color: white;
                    border: none;
                    border-radius: 3px;
                    cursor: pointer;
                    font-size: 12px;
                `;
                btn.onclick = action;
                return btn;
            }
            
            navBar.appendChild(createBtn('←', () => window.history.back()));
            navBar.appendChild(createBtn('→', () => window.history.forward()));
            navBar.appendChild(createBtn('⟳', () => window.location.reload()));
            
            if (document.body) {
                document.body.appendChild(navBar);
            } else {
                document.addEventListener('DOMContentLoaded', function() {
                    document.body.appendChild(navBar);
                });
            }
        })();
        """

def main():
    """Main entry point."""
    print("Starting OSRS Wiki Desktop App...")
    print("Ad blocker enabled")
    print("Using native webview (non-Chromium)")
    
    ad_blocker = AdBlocker()
    
    # Combine ad blocking and navigation scripts
    blocking_script = ad_blocker.get_blocking_script()
    navigation_script = ad_blocker.get_navigation_script()
    combined_script = blocking_script + "\n" + navigation_script
    
    # Create the window
    window = webview.create_window(
        title='OSRS Wiki - Desktop App',
        url='https://oldschool.runescape.wiki/',
        width=1200,
        height=800,
        min_size=(800, 600),
        resizable=True,
    )
    
    # Function to inject scripts - using a more reliable approach
    def setup_injection():
        import time
        import threading
        
        def inject_immediately():
            # Try immediate injection
            try:
                window.evaluate_js(combined_script)
                print("Initial script injection attempted")
            except:
                pass
        
        def inject_with_retries():
            # Multiple injection attempts
            for delay in [0.5, 1, 2, 3, 5]:
                try:
                    time.sleep(delay)
                    window.evaluate_js(combined_script)
                    print(f"Scripts injected at {delay}s")
                except Exception as e:
                    print(f"Injection failed at {delay}s: {e}")
        
        def inject_periodically():
            # Keep injecting periodically (mainly for navigation bar persistence)
            while True:
                time.sleep(3)
                try:
                    # Only inject navigation script periodically (ad blocker runs its own interval)
                    window.evaluate_js(navigation_script)
                except:
                    pass
        
        # Start all injection methods
        threading.Thread(target=inject_immediately, daemon=True).start()
        threading.Thread(target=inject_with_retries, daemon=True).start()
        threading.Thread(target=inject_periodically, daemon=True).start()
    
    # Start injection setup
    setup_injection()
    
    # Start webview (this blocks until window is closed)
    webview.start(
        debug=False,
        http_server=False,
    )


if __name__ == '__main__':
    main()

