function setAngularValue(el, value) {
  const nativeInputValueSetter = Object.getOwnPropertyDescriptor(
    window.HTMLInputElement.prototype, 'value'
  ).set;
  nativeInputValueSetter.call(el, value);
  el.dispatchEvent(new Event('input', { bubbles: true }));
  el.dispatchEvent(new Event('change', { bubbles: true }));
}

chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (msg.action !== 'fill') return;

  try {
    // Find username field (placeholder: CNIC/NTN)
    const uField = document.querySelector(
      'input[placeholder="CNIC/NTN"], input[placeholder*="CNIC"], input[type="text"]'
    );
    // Find password field
    const pField = document.querySelector(
      'input[type="password"], input[placeholder="Password"], input[placeholder*="password"]'
    );

    if (!uField || !pField) {
      sendResponse({ success: false, error: 'Fields not found on page.' });
      return;
    }

    uField.focus();
    setAngularValue(uField, msg.username);

    setTimeout(() => {
      pField.focus();
      setAngularValue(pField, msg.password);
      sendResponse({ success: true });
    }, 300);

  } catch (e) {
    sendResponse({ success: false, error: e.message });
  }

  return true; // keep message channel open for async response
});
