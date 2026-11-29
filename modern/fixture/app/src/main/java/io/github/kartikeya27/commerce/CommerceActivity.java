package io.github.kartikeya27.commerce;

import android.app.Activity;
import android.os.Bundle;
import android.content.Context;
import android.text.InputType;
import android.view.inputmethod.InputMethodManager;
import android.widget.*;

public final class CommerceActivity extends Activity {
    private LinearLayout panel;
    private int quantity;
    private boolean ordered;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        ScrollView scroll = new ScrollView(this);
        panel = new LinearLayout(this);
        panel.setOrientation(LinearLayout.VERTICAL);
        int padding = Math.round(32 * getResources().getDisplayMetrics().density);
        panel.setPadding(padding, padding, padding, padding);
        scroll.addView(panel);
        setContentView(scroll);
        login();
    }

    private TextView text(String label, String id) {
        TextView view = new TextView(this);
        view.setText(label);
        view.setTextSize(20);
        view.setContentDescription(id);
        panel.addView(view);
        return view;
    }
    private EditText field(String hint, String id, boolean secret) {
        EditText view = new EditText(this);
        view.setHint(hint);
        view.setContentDescription(id);
        view.setInputType(secret ? InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_VARIATION_PASSWORD
            : InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS);
        panel.addView(view);
        return view;
    }
    private Button button(String label, String id, Runnable action) {
        Button view = new Button(this);
        view.setText(label);
        view.setContentDescription(id);
        view.setOnClickListener(v -> action.run());
        panel.addView(view);
        return view;
    }
    private void login() {
        panel.removeAllViews();
        quantity = 0; ordered = false;
        text("Commerce demo", "login-title");
        EditText user = field("Username", "username", false);
        EditText password = field("Password", "password", true);
        TextView error = text("", "login-error");
        error.setVisibility(android.view.View.GONE);
        button("Sign in", "sign-in", () -> {
            ((InputMethodManager) getSystemService(Context.INPUT_METHOD_SERVICE))
                .hideSoftInputFromWindow(password.getWindowToken(), 0);
            if ("demo".contentEquals(user.getText()) && "demo".contentEquals(password.getText())) {
                catalog();
            } else {
                error.setText("Invalid demo credentials");
                error.setVisibility(android.view.View.VISIBLE);
            }
        });
    }
    private void catalog() {
        panel.removeAllViews();
        text("Catalog", "catalog");
        text("Demo headphones", "product");
        button("Add headphones", "add-item", () -> { quantity++; ordered = false; catalog(); });
        text("Cart: " + quantity, "cart-count");
        button("Remove item", "remove-item", () -> { quantity = Math.max(0, quantity - 1); catalog(); })
            .setEnabled(quantity > 0);
        button("Place demo order", "checkout", () -> { quantity = 0; ordered = true; catalog(); })
            .setEnabled(quantity > 0);
        if (ordered) text("Demo order confirmed", "confirmation");
        button("Sign out", "sign-out", this::login);
    }
}
