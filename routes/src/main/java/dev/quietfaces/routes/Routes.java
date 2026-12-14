package dev.quietfaces.routes;

import android.app.Activity;
import android.content.*;
import android.graphics.Color;
import android.graphics.drawable.GradientDrawable;
import android.net.Uri;
import android.os.Bundle;
import android.view.*;
import android.widget.*;

public class Routes extends Activity {
    private final String[] names = {"Home", "Work", "Custom"};
    private SharedPreferences saved;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        saved = getSharedPreferences("places", MODE_PRIVATE);
        menu();
    }

    private int dp(int n) { return Math.round(n * getResources().getDisplayMetrics().density); }

    private LinearLayout page() {
        ScrollView scroll = new ScrollView(this);
        scroll.setFillViewport(true);
        scroll.setBackgroundColor(Color.BLACK);
        LinearLayout column = new LinearLayout(this);
        column.setOrientation(LinearLayout.VERTICAL);
        column.setGravity(Gravity.CENTER);
        column.setPadding(dp(24), dp(23), dp(24), dp(23));
        scroll.addView(column);
        setContentView(scroll);
        return column;
    }

    private Button button(LinearLayout parent, String text, int color) {
        Button b = new Button(this);
        b.setText(text);
        b.setAllCaps(false);
        b.setTextSize(17);
        b.setTextColor(color);
        GradientDrawable bg = new GradientDrawable();
        bg.setColor(0xff20282c);
        bg.setCornerRadius(dp(26));
        b.setBackground(new android.graphics.drawable.RippleDrawable(
            android.content.res.ColorStateList.valueOf(0x55ffffff), bg, null));
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(-1, dp(48));
        lp.setMargins(0,dp(2),0,dp(2));
        parent.addView(b,lp);
        return b;
    }

    private void menu() {
        LinearLayout column = page();
        for (String name : names) {
            String place = saved.getString(name, "");
            Button b = button(column, name, place.isEmpty() ? 0xffa8dbe8 : 0xffceff80);
            b.setOnLongClickListener(v -> { edit(name, place); return true; });
            b.setOnClickListener(v -> {
                if (place.isEmpty()) { edit(name, place); return; }
                Intent map = new Intent(Intent.ACTION_VIEW,
                    Uri.parse("google.navigation:q=" + Uri.encode(place)))
                    .setPackage("com.google.android.apps.maps");
                try { startActivity(map); finish(); }
                catch (ActivityNotFoundException e) {
                    Toast.makeText(this,"Install Google Maps",Toast.LENGTH_LONG).show();
                }
            });
        }
    }

    private void edit(String name, String place) {
        LinearLayout column = page();
        TextView title = new TextView(this);
        title.setText(name);
        title.setTextSize(18);
        column.addView(title);
        EditText field = new EditText(this);
        field.setHint("Address or place");
        field.setText(place);
        field.setSingleLine();
        field.setTextSize(15);
        column.addView(field, -1, dp(48));
        button(column, "Save", 0xffceff80).setOnClickListener(v -> {
            String value = field.getText().toString().trim();
            if (value.isEmpty()) { field.setError("Enter a destination"); return; }
            saved.edit().putString(name,value).apply();
            menu();
        });
        button(column, place.isEmpty() ? "Cancel" : "Clear", Color.WHITE).setOnClickListener(v -> {
            saved.edit().remove(name).apply();
            menu();
        });
    }
}
