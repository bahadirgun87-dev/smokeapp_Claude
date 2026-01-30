# 📝 Example Test Scenarios

Real-world smoke test examples for common e-commerce flows.

## 🛒 Basic Checkout Flow

Tests the most critical path: from homepage to checkout.

```json
[
  {
    "step_name": "Navigate to homepage",
    "action_type": "navigate",
    "selector": null,
    "value": "https://yourstore.com",
    "step_order": 1,
    "timeout": 30000
  },
  {
    "step_name": "Search for product",
    "action_type": "fill",
    "selector": "#search-input",
    "value": "laptop",
    "step_order": 2,
    "timeout": 30000
  },
  {
    "step_name": "Click search button",
    "action_type": "click",
    "selector": "button[type='submit']",
    "value": null,
    "step_order": 3,
    "timeout": 30000
  },
  {
    "step_name": "Wait for results",
    "action_type": "wait",
    "selector": null,
    "value": "2000",
    "step_order": 4,
    "timeout": 30000
  },
  {
    "step_name": "Verify search results",
    "action_type": "check_text",
    "selector": null,
    "value": "Search Results",
    "step_order": 5,
    "timeout": 30000
  },
  {
    "step_name": "Click first product",
    "action_type": "click",
    "selector": ".product-card:first-child a",
    "value": null,
    "step_order": 6,
    "timeout": 30000
  },
  {
    "step_name": "Verify product detail page",
    "action_type": "check_element",
    "selector": "#product-details",
    "value": null,
    "step_order": 7,
    "timeout": 30000
  },
  {
    "step_name": "Check add to cart button exists",
    "action_type": "check_element",
    "selector": "#add-to-cart",
    "value": null,
    "step_order": 8,
    "timeout": 30000
  },
  {
    "step_name": "Click add to cart",
    "action_type": "click",
    "selector": "#add-to-cart",
    "value": null,
    "step_order": 9,
    "timeout": 30000
  },
  {
    "step_name": "Verify cart updated",
    "action_type": "check_element",
    "selector": ".cart-count",
    "value": null,
    "step_order": 10,
    "timeout": 30000
  }
]
```

## 🔐 Login Flow

Verify authentication is working.

```json
[
  {
    "step_name": "Navigate to login page",
    "action_type": "navigate",
    "selector": null,
    "value": "https://yourstore.com/login",
    "step_order": 1,
    "timeout": 30000
  },
  {
    "step_name": "Check email field exists",
    "action_type": "check_element",
    "selector": "#email",
    "value": null,
    "step_order": 2,
    "timeout": 30000
  },
  {
    "step_name": "Check password field exists",
    "action_type": "check_element",
    "selector": "#password",
    "value": null,
    "step_order": 3,
    "timeout": 30000
  },
  {
    "step_name": "Check login button exists",
    "action_type": "check_element",
    "selector": "button[type='submit']",
    "value": null,
    "step_order": 4,
    "timeout": 30000
  },
  {
    "step_name": "Check forgot password link",
    "action_type": "check_text",
    "selector": null,
    "value": "Forgot Password",
    "step_order": 5,
    "timeout": 30000
  }
]
```

## 🏠 Homepage Health Check

Quick check that homepage loads correctly.

```json
[
  {
    "step_name": "Load homepage",
    "action_type": "navigate",
    "selector": null,
    "value": "https://yourstore.com",
    "step_order": 1,
    "timeout": 30000
  },
  {
    "step_name": "Check header exists",
    "action_type": "check_element",
    "selector": "header",
    "value": null,
    "step_order": 2,
    "timeout": 30000
  },
  {
    "step_name": "Check logo exists",
    "action_type": "check_element",
    "selector": ".logo",
    "value": null,
    "step_order": 3,
    "timeout": 30000
  },
  {
    "step_name": "Check search bar exists",
    "action_type": "check_element",
    "selector": "#search",
    "value": null,
    "step_order": 4,
    "timeout": 30000
  },
  {
    "step_name": "Check cart icon exists",
    "action_type": "check_element",
    "selector": ".cart-icon",
    "value": null,
    "step_order": 5,
    "timeout": 30000
  },
  {
    "step_name": "Check footer exists",
    "action_type": "check_element",
    "selector": "footer",
    "value": null,
    "step_order": 6,
    "timeout": 30000
  }
]
```

## 🔍 Category Navigation

Test browsing through categories.

```json
[
  {
    "step_name": "Navigate to homepage",
    "action_type": "navigate",
    "selector": null,
    "value": "https://yourstore.com",
    "step_order": 1,
    "timeout": 30000
  },
  {
    "step_name": "Click electronics category",
    "action_type": "click",
    "selector": "a[href*='electronics']",
    "value": null,
    "step_order": 2,
    "timeout": 30000
  },
  {
    "step_name": "Wait for category page",
    "action_type": "wait",
    "selector": null,
    "value": "2000",
    "step_order": 3,
    "timeout": 30000
  },
  {
    "step_name": "Verify category title",
    "action_type": "check_text",
    "selector": null,
    "value": "Electronics",
    "step_order": 4,
    "timeout": 30000
  },
  {
    "step_name": "Check products loaded",
    "action_type": "check_element",
    "selector": ".product-list",
    "value": null,
    "step_order": 5,
    "timeout": 30000
  },
  {
    "step_name": "Check filter sidebar",
    "action_type": "check_element",
    "selector": ".filters",
    "value": null,
    "step_order": 6,
    "timeout": 30000
  }
]
```

## 📦 Product Detail Page

Verify product pages load correctly.

```json
[
  {
    "step_name": "Navigate to product",
    "action_type": "navigate",
    "selector": null,
    "value": "https://yourstore.com/products/sample-product",
    "step_order": 1,
    "timeout": 30000
  },
  {
    "step_name": "Check product image",
    "action_type": "check_element",
    "selector": ".product-image",
    "value": null,
    "step_order": 2,
    "timeout": 30000
  },
  {
    "step_name": "Check product title",
    "action_type": "check_element",
    "selector": "h1.product-title",
    "value": null,
    "step_order": 3,
    "timeout": 30000
  },
  {
    "step_name": "Check price",
    "action_type": "check_element",
    "selector": ".price",
    "value": null,
    "step_order": 4,
    "timeout": 30000
  },
  {
    "step_name": "Check description",
    "action_type": "check_element",
    "selector": ".product-description",
    "value": null,
    "step_order": 5,
    "timeout": 30000
  },
  {
    "step_name": "Check add to cart button",
    "action_type": "check_element",
    "selector": "#add-to-cart",
    "value": null,
    "step_order": 6,
    "timeout": 30000
  },
  {
    "step_name": "Check quantity selector",
    "action_type": "check_element",
    "selector": "input[name='quantity']",
    "value": null,
    "step_order": 7,
    "timeout": 30000
  }
]
```

## 📧 Newsletter Signup

Test newsletter form.

```json
[
  {
    "step_name": "Navigate to homepage",
    "action_type": "navigate",
    "selector": null,
    "value": "https://yourstore.com",
    "step_order": 1,
    "timeout": 30000
  },
  {
    "step_name": "Scroll to newsletter",
    "action_type": "wait",
    "selector": null,
    "value": "1000",
    "step_order": 2,
    "timeout": 30000
  },
  {
    "step_name": "Check newsletter section",
    "action_type": "check_element",
    "selector": ".newsletter-signup",
    "value": null,
    "step_order": 3,
    "timeout": 30000
  },
  {
    "step_name": "Check email input",
    "action_type": "check_element",
    "selector": "input[type='email']",
    "value": null,
    "step_order": 4,
    "timeout": 30000
  },
  {
    "step_name": "Check subscribe button",
    "action_type": "check_element",
    "selector": "button.subscribe",
    "value": null,
    "step_order": 5,
    "timeout": 30000
  }
]
```

## 🛍️ Cart Operations

Test shopping cart functionality.

```json
[
  {
    "step_name": "Navigate to cart",
    "action_type": "navigate",
    "selector": null,
    "value": "https://yourstore.com/cart",
    "step_order": 1,
    "timeout": 30000
  },
  {
    "step_name": "Check cart container",
    "action_type": "check_element",
    "selector": ".cart-container",
    "value": null,
    "step_order": 2,
    "timeout": 30000
  },
  {
    "step_name": "Check cart total",
    "action_type": "check_element",
    "selector": ".cart-total",
    "value": null,
    "step_order": 3,
    "timeout": 30000
  },
  {
    "step_name": "Check checkout button",
    "action_type": "check_element",
    "selector": ".checkout-button",
    "value": null,
    "step_order": 4,
    "timeout": 30000
  },
  {
    "step_name": "Check continue shopping link",
    "action_type": "check_text",
    "selector": null,
    "value": "Continue Shopping",
    "step_order": 5,
    "timeout": 30000
  }
]
```

## 💡 Tips for Writing Scenarios

1. **Keep it simple**: Test critical paths only
2. **Be specific**: Use unique selectors (IDs > classes > generic)
3. **Add waits**: After navigation or AJAX calls
4. **Verify visually**: Use check_element for important UI elements
5. **Order matters**: step_order determines execution sequence
6. **Use meaningful names**: Make debugging easier
7. **Set realistic timeouts**: Slower networks need more time

## 🎯 Selector Best Practices

```javascript
// Good selectors (stable, unique)
#login-button
[data-testid="checkout-btn"]
input[name="email"]

// Bad selectors (fragile, generic)
div > div > button:nth-child(2)
.btn-primary
button
```

## 🔄 Bulk Import via API

Use bulk endpoint to import multiple scenarios at once:

```bash
curl -X POST http://localhost:8000/api/scenarios/bulk \
  -H "Content-Type: application/json" \
  -d @scenarios.json
```

Where `scenarios.json` contains an array of scenario objects.

---

**Need more examples?** Open a GitHub issue with your use case!
