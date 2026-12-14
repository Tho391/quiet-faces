package dev.quietfaces.phone;

import android.annotation.SuppressLint;
import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.content.res.ColorStateList;
import android.graphics.Color;
import android.graphics.Insets;
import android.graphics.Typeface;
import android.graphics.drawable.Drawable;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.RippleDrawable;
import android.os.Build;
import android.os.Bundle;
import android.text.Editable;
import android.text.TextUtils;
import android.text.TextWatcher;
import android.view.Gravity;
import android.view.MotionEvent;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.view.animation.DecelerateInterpolator;
import android.view.animation.OvershootInterpolator;
import android.view.inputmethod.EditorInfo;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.HorizontalScrollView;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;
import android.window.OnBackInvokedDispatcher;
import com.google.android.gms.wearable.MessageClient;
import com.google.android.gms.wearable.Wearable;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Locale;

public class MainActivity extends Activity {
    private static final int BG = 0xff0b1114;
    private static final int CARD = 0xff141e22;
    private static final int CARD_SELECTED = 0xff1b2a30;
    private static final int STAGE = 0xff10181c;
    private static final int BORDER = 0xff223139;
    private static final int TEXT = 0xfff1f6f2;
    private static final int MUTED = 0xff9eb3b0;
    private static final int MINT = 0xffb9f0d0;
    private static final int RIPPLE_LIGHT = 0x26b9f0d0;
    private static final int RIPPLE_DARK = 0x260b1114;

    private final String[] collections = {
        "Everyday", "Energy & Endurance", "Health & Activity", "Outdoor & Lifestyle",
        "Technology & Utility", "Art & Personality", "Emotion", "Avant-garde",
        "Life & Time", "Prestige"
    };
    private final ArrayList<String> names = new ArrayList<>();

    private LinearLayout results;
    private LinearLayout filters;
    private String query = "";
    private String collection = "All";
    private TextView count;
    private FrameLayout appContainer;
    private View galleryView;
    private View detailView;
    private TextView activeSendButton;
    private boolean detailOpen;
    private boolean closingDetail;
    private boolean sending;
    private int requestNumber;

    private final MessageClient.OnMessageReceivedListener messages = event -> {
        if (event.getPath().equals("/quietfaces/result")) {
            String result = new String(event.getData(), StandardCharsets.UTF_8);
            runOnUiThread(() -> {
                setSendingState(false);
                new AlertDialog.Builder(this)
                    .setTitle("Watch update")
                    .setMessage(result)
                    .setPositiveButton("OK", null)
                    .show();
            });
        }
    };

    @Override
    protected void onStart() {
        super.onStart();
        Wearable.getMessageClient(this).addListener(messages);
    }

    @Override
    protected void onStop() {
        Wearable.getMessageClient(this).removeListener(messages);
        super.onStop();
    }

    private void setSendingState(boolean active) {
        sending = active;
        if (activeSendButton != null) {
            activeSendButton.setText(active ? "Sending to watch…" : "Send to watch");
            activeSendButton.setAlpha(active ? 0.65f : 1f);
            activeSendButton.setEnabled(!active);
        }
    }

    private void sendFace(String name) {
        if (sending) return;
        setSendingState(true);
        final int request = ++requestNumber;
        Toast.makeText(this, "Connecting to your watch…", Toast.LENGTH_SHORT).show();
        Wearable.getNodeClient(this).getConnectedNodes().addOnSuccessListener(nodes -> {
            if (nodes.size() != 1) {
                setSendingState(false);
                new AlertDialog.Builder(this)
                    .setMessage(nodes.isEmpty()
                        ? "No watch is connected. Connect your watch and ensure the Quiet Faces watch companion is installed."
                        : "More than one watch is connected. Connect only the watch you want to update.")
                    .setPositiveButton("OK", null)
                    .show();
                return;
            }
            Wearable.getMessageClient(this)
                .sendMessage(nodes.get(0).getId(), "/quietfaces/install", name.toLowerCase(Locale.ROOT).getBytes(StandardCharsets.UTF_8))
                .addOnSuccessListener(id -> Toast.makeText(this, "Request sent to watch", Toast.LENGTH_SHORT).show())
                .addOnFailureListener(e -> {
                    setSendingState(false);
                    new AlertDialog.Builder(this)
                        .setMessage("Unable to reach the watch: " + e.getMessage())
                        .setPositiveButton("OK", null)
                        .show();
                });
            new android.os.Handler(getMainLooper()).postDelayed(() -> {
                if (sending && request == requestNumber) {
                    setSendingState(false);
                    new AlertDialog.Builder(this)
                        .setMessage("No response from the watch. Check that the Quiet Faces watch companion is installed and connected.")
                        .setPositiveButton("OK", null)
                        .show();
                }
            }, 45000);
        }).addOnFailureListener(e -> {
            setSendingState(false);
            Toast.makeText(this, "Could not find watch: " + e.getMessage(), Toast.LENGTH_LONG).show();
        });
    }

    private int dp(float value) {
        return (int) (value * getResources().getDisplayMetrics().density + 0.5f);
    }

    private TextView label(String value, int size, int color) {
        TextView t = new TextView(this);
        t.setText(value);
        t.setTextSize(size);
        t.setTextColor(color);
        return t;
    }

    private GradientDrawable borderedShape(int color, int radiusDp, int strokeWidthDp, int strokeColor) {
        GradientDrawable d = new GradientDrawable();
        d.setColor(color);
        d.setCornerRadius(dp(radiusDp));
        if (strokeWidthDp > 0) {
            d.setStroke(dp(strokeWidthDp), strokeColor);
        }
        return d;
    }

    private Drawable rippleBackground(int fillColor, int radiusDp, int strokeDp, int strokeColor, int rippleColor) {
        GradientDrawable content = borderedShape(fillColor, radiusDp, strokeDp, strokeColor);
        return new RippleDrawable(ColorStateList.valueOf(rippleColor), content, null);
    }

    @SuppressLint("ClickableViewAccessibility")
    private void attachPressScale(View view, float pressedScale) {
        view.setOnTouchListener((v, event) -> {
            switch (event.getActionMasked()) {
                case MotionEvent.ACTION_DOWN:
                    v.animate().cancel();
                    v.animate().scaleX(pressedScale).scaleY(pressedScale).setDuration(90).setInterpolator(new DecelerateInterpolator()).start();
                    break;
                case MotionEvent.ACTION_UP:
                case MotionEvent.ACTION_CANCEL:
                    v.animate().cancel();
                    v.animate().scaleX(1f).scaleY(1f).setDuration(150).setInterpolator(new DecelerateInterpolator()).start();
                    break;
                default:
                    break;
            }
            return false;
        });
    }

    private void bounceView(View view, float startScale, float tension, int durationMs) {
        view.animate().cancel();
        view.setScaleX(startScale);
        view.setScaleY(startScale);
        view.animate().scaleX(1f).scaleY(1f).setDuration(durationMs).setInterpolator(new OvershootInterpolator(tension)).start();
    }

    private TextView action(String title) {
        TextView b = label(title, 15, 0xff10251b);
        b.setTypeface(null, Typeface.BOLD);
        b.setGravity(Gravity.CENTER);
        b.setPadding(dp(18), dp(14), dp(18), dp(14));
        b.setBackground(rippleBackground(MINT, 26, 0, 0, RIPPLE_DARK));
        b.setClickable(true);
        attachPressScale(b, 0.97f);
        return b;
    }

    private Drawable loadAssetDrawable(String assetPath) {
        try {
            return Drawable.createFromStream(getAssets().open(assetPath), null);
        } catch (Exception ignored) {
            return null;
        }
    }

    private Watch5ProPreview watchPreview(String name, Watch5ProPreview.Mode mode) {
        Watch5ProPreview view = new Watch5ProPreview(this, mode);
        view.setFaceDrawable(loadAssetDrawable("faces/" + name.toLowerCase(Locale.ROOT) + ".png"), false);
        view.setFaceContentDescription(name + " watch face preview");
        return view;
    }

    @SuppressWarnings("deprecation")
    private void configureSystemBars() {
        if (Build.VERSION.SDK_INT >= 30) {
            getWindow().setDecorFitsSystemWindows(false);
            WindowInsetsController controller = getWindow().getInsetsController();
            if (controller != null) {
                controller.setSystemBarsAppearance(
                    0,
                    WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS
                        | WindowInsetsController.APPEARANCE_LIGHT_NAVIGATION_BARS
                );
            }
        }
        getWindow().setStatusBarColor(Build.VERSION.SDK_INT >= 30 ? Color.TRANSPARENT : BG);
        getWindow().setNavigationBarColor(Build.VERSION.SDK_INT >= 30 ? Color.TRANSPARENT : BG);
    }

    @SuppressWarnings("deprecation")
    private void applySystemInsets(View target, int leftDp, int topDp, int rightDp, int bottomDp) {
        final int baseLeft = dp(leftDp);
        final int baseTop = dp(topDp);
        final int baseRight = dp(rightDp);
        final int baseBottom = dp(bottomDp);
        target.setPadding(baseLeft, baseTop, baseRight, baseBottom);
        target.setOnApplyWindowInsetsListener((v, insets) -> {
            int l;
            int t;
            int r;
            int b;
            if (Build.VERSION.SDK_INT >= 30) {
                Insets bars = insets.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout());
                l = bars.left;
                t = bars.top;
                r = bars.right;
                b = bars.bottom;
            } else {
                l = insets.getSystemWindowInsetLeft();
                t = insets.getSystemWindowInsetTop();
                r = insets.getSystemWindowInsetRight();
                b = insets.getSystemWindowInsetBottom();
            }
            v.setPadding(baseLeft + l, baseTop + t, baseRight + r, baseBottom + b);
            return insets;
        });
    }

    private boolean favorite(String name) {
        return getPreferences(MODE_PRIVATE).getBoolean("favorite_" + name, false);
    }

    private void toggleFavorite(String name) {
        getPreferences(MODE_PRIVATE).edit().putBoolean("favorite_" + name, !favorite(name)).apply();
    }

    private int favoriteCount() {
        int total = 0;
        for (String name : names) {
            if (favorite(name)) total++;
        }
        return total;
    }

    private void openWearable() {
        Intent launch = getPackageManager().getLaunchIntentForPackage("com.samsung.android.app.watchmanager");
        if (launch != null) {
            startActivity(launch);
        } else {
            new AlertDialog.Builder(this)
                .setMessage("Open Galaxy Wearable from your phone’s app list.")
                .setPositiveButton("OK", null)
                .show();
        }
    }

    @Override
    public void onCreate(Bundle state) {
        super.onCreate(state);
        if (Build.VERSION.SDK_INT >= 33) {
            getOnBackInvokedDispatcher().registerOnBackInvokedCallback(
                OnBackInvokedDispatcher.PRIORITY_DEFAULT,
                () -> {
                    if (detailOpen) closeDetail();
                    else finish();
                }
            );
        }
        try (BufferedReader reader = new BufferedReader(new InputStreamReader(getAssets().open("names.txt")))) {
            String line;
            while ((line = reader.readLine()) != null) {
                names.add(line);
            }
        } catch (Exception ignored) {}

        ScrollView scroll = new ScrollView(this);
        scroll.setFillViewport(true);
        scroll.setBackgroundColor(BG);

        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        applySystemInsets(root, 18, 14, 18, 28);

        // Compact header row with title on left and Galaxy Wearable shortcut pill on right
        LinearLayout headerRow = new LinearLayout(this);
        headerRow.setGravity(Gravity.CENTER_VERTICAL);
        headerRow.setPadding(0, 0, 0, dp(16));

        LinearLayout titleCol = new LinearLayout(this);
        titleCol.setOrientation(LinearLayout.VERTICAL);
        TextView eyebrow = label("QUIET FACES", 11, MINT);
        eyebrow.setLetterSpacing(0.14f);
        eyebrow.setTypeface(null, Typeface.BOLD);
        titleCol.addView(eyebrow);

        TextView title = label("Watch Faces", 30, TEXT);
        title.setTypeface(null, Typeface.BOLD);
        titleCol.addView(title);

        TextView subtitle = label("30 designs for Galaxy Watch5 Pro", 13, MUTED);
        subtitle.setPadding(0, dp(2), 0, 0);
        titleCol.addView(subtitle);
        headerRow.addView(titleCol, new LinearLayout.LayoutParams(0, -2, 1));

        TextView wearableBtn = label("Wearable ↗", 13, MINT);
        wearableBtn.setTypeface(null, Typeface.BOLD);
        wearableBtn.setPadding(dp(14), dp(9), dp(14), dp(9));
        wearableBtn.setBackground(rippleBackground(CARD, 20, 1, BORDER, RIPPLE_LIGHT));
        wearableBtn.setClickable(true);
        wearableBtn.setOnClickListener(v -> openWearable());
        headerRow.addView(wearableBtn);
        root.addView(headerRow);

        // Search box with icon and dynamic clear button
        LinearLayout searchBox = new LinearLayout(this);
        searchBox.setGravity(Gravity.CENTER_VERTICAL);
        searchBox.setPadding(dp(14), 0, dp(10), 0);
        searchBox.setBackground(borderedShape(CARD, 18, 1, BORDER));

        TextView searchIcon = label("⌕", 18, MUTED);
        searchIcon.setPadding(0, 0, dp(8), 0);
        searchBox.addView(searchIcon);

        EditText search = new EditText(this);
        search.setSingleLine(true);
        search.setBackground(null);
        search.setTextColor(TEXT);
        search.setHintTextColor(MUTED);
        search.setHint("Search 30 watch faces");
        search.setTextSize(15);
        search.setImeOptions(EditorInfo.IME_ACTION_DONE);
        searchBox.addView(search, new LinearLayout.LayoutParams(0, dp(48), 1));

        TextView clearSearch = label("✕", 14, MUTED);
        clearSearch.setPadding(dp(10), dp(10), dp(6), dp(10));
        clearSearch.setVisibility(View.GONE);
        clearSearch.setContentDescription("Clear search");
        clearSearch.setOnClickListener(v -> search.setText(""));
        searchBox.addView(clearSearch);

        LinearLayout.LayoutParams searchParams = new LinearLayout.LayoutParams(-1, -2);
        searchParams.setMargins(0, 0, 0, dp(12));
        root.addView(searchBox, searchParams);

        search.addTextChangedListener(new TextWatcher() {
            @Override public void beforeTextChanged(CharSequence s, int st, int c, int a) {}
            @Override public void onTextChanged(CharSequence s, int st, int before, int n) {
                query = s.toString().trim().toLowerCase(Locale.ROOT);
                clearSearch.setVisibility(query.isEmpty() ? View.GONE : View.VISIBLE);
                render(false);
            }
            @Override public void afterTextChanged(Editable e) {}
        });

        HorizontalScrollView horizontal = new HorizontalScrollView(this);
        horizontal.setHorizontalScrollBarEnabled(false);
        filters = new LinearLayout(this);
        horizontal.addView(filters);
        root.addView(horizontal);

        count = label("", 13, MUTED);
        count.setPadding(dp(2), dp(14), 0, dp(4));
        root.addView(count);

        results = new LinearLayout(this);
        results.setOrientation(LinearLayout.VERTICAL);
        root.addView(results);

        scroll.addView(root);
        galleryView = scroll;
        appContainer = new FrameLayout(this);
        appContainer.setBackgroundColor(BG);
        appContainer.addView(galleryView, new FrameLayout.LayoutParams(-1, -1));
        setContentView(appContainer);
        configureSystemBars();
        appContainer.requestApplyInsets();
        renderFilters();
        render(true);
    }

    private void renderFilters() {
        filters.removeAllViews();
        ArrayList<String> choices = new ArrayList<>();
        choices.add("All");
        choices.add("Favorites");
        for (String s : collections) {
            choices.add(s);
        }
        int favs = favoriteCount();
        for (String choice : choices) {
            boolean selected = choice.equals(collection);
            String display = choice.equals("Favorites") && favs > 0 ? "Favorites · " + favs : choice;
            TextView chip = label(display, 13, selected ? 0xff10251b : TEXT);
            if (selected) chip.setTypeface(null, Typeface.BOLD);
            chip.setPadding(dp(14), dp(8), dp(14), dp(8));
            chip.setBackground(selected
                ? rippleBackground(MINT, 20, 0, 0, RIPPLE_DARK)
                : rippleBackground(CARD, 20, 1, BORDER, RIPPLE_LIGHT));
            chip.setContentDescription("Filter " + choice);
            chip.setClickable(true);
            LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(-2, -2);
            p.setMargins(0, 0, dp(8), 0);
            filters.addView(chip, p);
            chip.setOnClickListener(v -> {
                collection = choice;
                renderFilters();
                render(true);
            });
        }
    }

    private void render(boolean animateCards) {
        if (results == null) return;
        results.removeAllViews();

        ArrayList<Integer> matches = new ArrayList<>();
        for (int i = 0; i < names.size(); i++) {
            String name = names.get(i);
            if (!name.toLowerCase(Locale.ROOT).contains(query)) continue;
            if (collection.equals("Favorites") && !favorite(name)) continue;
            if (!collection.equals("All") && !collection.equals("Favorites") && !collection.equals(collections[i / 3])) continue;
            matches.add(i);
        }

        count.setText(matches.size() + " " + (matches.size() == 1 ? "face" : "faces"));

        if (matches.isEmpty()) {
            TextView empty = label("No faces found. Try another search or filter.", 15, MUTED);
            empty.setPadding(dp(2), dp(24), 0, 0);
            results.addView(empty);
            return;
        }

        int cardIndex = 0;
        for (int m = 0; m < matches.size(); m += 2) {
            LinearLayout row = new LinearLayout(this);
            row.setOrientation(LinearLayout.HORIZONTAL);
            LinearLayout.LayoutParams rowParams = new LinearLayout.LayoutParams(-1, -2);
            rowParams.setMargins(0, dp(10), 0, 0);
            results.addView(row, rowParams);

            LinearLayout leftCard = createGridCard(matches.get(m));
            if (animateCards && cardIndex < 8) {
                animateCardEntrance(leftCard, cardIndex);
            }
            cardIndex++;
            row.addView(leftCard, new LinearLayout.LayoutParams(0, -2, 1));

            View gap = new View(this);
            row.addView(gap, new LinearLayout.LayoutParams(dp(12), 1));

            if (m + 1 < matches.size()) {
                LinearLayout rightCard = createGridCard(matches.get(m + 1));
                if (animateCards && cardIndex < 8) {
                    animateCardEntrance(rightCard, cardIndex);
                }
                cardIndex++;
                row.addView(rightCard, new LinearLayout.LayoutParams(0, -2, 1));
            } else {
                row.addView(new View(this), new LinearLayout.LayoutParams(0, 1, 1));
            }
        }
    }

    private void animateCardEntrance(View card, int order) {
        card.setAlpha(0f);
        card.setTranslationY(dp(14));
        card.animate()
            .alpha(1f)
            .translationY(0f)
            .setDuration(220)
            .setStartDelay(order * 26L)
            .setInterpolator(new DecelerateInterpolator(1.8f))
            .start();
    }

    private LinearLayout createGridCard(int index) {
        String name = names.get(index);
        LinearLayout card = new LinearLayout(this);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setGravity(Gravity.CENTER_HORIZONTAL);
        card.setPadding(dp(12), dp(12), dp(12), dp(14));
        card.setBackground(rippleBackground(CARD, 22, 1, BORDER, RIPPLE_LIGHT));
        card.setClickable(true);
        attachPressScale(card, 0.965f);

        // Top meta row: index number on left, favorite toggle on right
        LinearLayout topRow = new LinearLayout(this);
        topRow.setGravity(Gravity.CENTER_VERTICAL);
        TextView num = label(String.format(Locale.ROOT, "%02d", index + 1), 11, MUTED);
        num.setTypeface(null, Typeface.BOLD);
        topRow.addView(num, new LinearLayout.LayoutParams(0, -2, 1));

        boolean isFav = favorite(name);
        TextView star = label(isFav ? "★" : "☆", 20, isFav ? MINT : MUTED);
        star.setPadding(dp(6), dp(2), dp(2), dp(4));
        star.setContentDescription((isFav ? "Remove " : "Add ") + name + " favorite");
        star.setOnClickListener(v -> {
            toggleFavorite(name);
            boolean nowFav = favorite(name);
            star.setText(nowFav ? "★" : "☆");
            star.setTextColor(nowFav ? MINT : MUTED);
            star.setContentDescription((nowFav ? "Remove " : "Add ") + name + " favorite");
            bounceView(star, 0.72f, 2.4f, 260);
            renderFilters();
            if (collection.equals("Favorites")) {
                render(false);
            }
        });
        topRow.addView(star);
        card.addView(topRow, new LinearLayout.LayoutParams(-1, -2));

        Watch5ProPreview preview = watchPreview(name, Watch5ProPreview.Mode.COMPACT);
        LinearLayout.LayoutParams previewParams = new LinearLayout.LayoutParams(
            preview.getLayoutParams().width, preview.getLayoutParams().height
        );
        previewParams.setMargins(0, dp(2), 0, dp(8));
        card.addView(preview, previewParams);

        TextView title = label(name, 17, TEXT);
        title.setTypeface(null, Typeface.BOLD);
        title.setGravity(Gravity.CENTER);
        title.setSingleLine(true);
        title.setEllipsize(TextUtils.TruncateAt.END);
        card.addView(title);

        TextView tag = label(collections[index / 3].toUpperCase(Locale.ROOT), 10, MUTED);
        tag.setGravity(Gravity.CENTER);
        tag.setSingleLine(true);
        tag.setEllipsize(TextUtils.TruncateAt.END);
        tag.setPadding(0, dp(3), 0, 0);
        card.addView(tag);

        card.setOnClickListener(v -> showFace(name, index));
        return card;
    }

    private void closeDetail() {
        if (!detailOpen || closingDetail) return;
        closingDetail = true;
        detailOpen = false;
        activeSendButton = null;
        final View closingView = detailView;
        detailView = null;

        galleryView.animate().cancel();
        galleryView.animate()
            .scaleX(1f)
            .scaleY(1f)
            .alpha(1f)
            .setDuration(200)
            .setInterpolator(new DecelerateInterpolator(1.6f))
            .start();

        if (closingView != null) {
            closingView.animate().cancel();
            closingView.animate()
                .alpha(0f)
                .translationY(dp(24))
                .setDuration(180)
                .setInterpolator(new DecelerateInterpolator(1.5f))
                .withEndAction(() -> {
                    appContainer.removeView(closingView);
                    closingDetail = false;
                    renderFilters();
                    render(false);
                })
                .start();
        } else {
            closingDetail = false;
            renderFilters();
            render(false);
        }
    }

    @SuppressLint("GestureBackNavigation")
    @Override
    public void onBackPressed() {
        if (detailOpen) closeDetail();
        else super.onBackPressed();
    }

    private void showFace(String name, int index) {
        if (detailOpen || closingDetail) return;
        detailOpen = true;
        final String[] suffix = {""};

        ScrollView page = new ScrollView(this);
        page.setFillViewport(true);
        page.setBackgroundColor(BG);

        LinearLayout body = new LinearLayout(this);
        body.setOrientation(LinearLayout.VERTICAL);
        applySystemInsets(body, 18, 12, 18, 28);

        // Top navigation bar: Back pill + Favorite toggle pill
        LinearLayout topBar = new LinearLayout(this);
        topBar.setGravity(Gravity.CENTER_VERTICAL);
        topBar.setPadding(0, 0, 0, dp(12));

        TextView back = label("←  Collection", 14, MINT);
        back.setTypeface(null, Typeface.BOLD);
        back.setPadding(dp(12), dp(8), dp(14), dp(8));
        back.setBackground(rippleBackground(CARD, 20, 1, BORDER, RIPPLE_LIGHT));
        back.setClickable(true);
        back.setOnClickListener(v -> onBackPressed());
        topBar.addView(back);

        topBar.addView(new View(this), new LinearLayout.LayoutParams(0, 1, 1));

        TextView favToggle = label("", 13, TEXT);
        favToggle.setTypeface(null, Typeface.BOLD);
        favToggle.setPadding(dp(14), dp(8), dp(14), dp(8));
        favToggle.setClickable(true);
        Runnable syncFavPill = () -> {
            boolean isFav = favorite(name);
            favToggle.setText(isFav ? "★  Saved" : "☆  Save");
            favToggle.setTextColor(isFav ? MINT : TEXT);
            favToggle.setBackground(isFav
                ? rippleBackground(CARD_SELECTED, 20, 1, MINT, RIPPLE_LIGHT)
                : rippleBackground(CARD, 20, 1, BORDER, RIPPLE_LIGHT));
        };
        syncFavPill.run();
        favToggle.setOnClickListener(v -> {
            toggleFavorite(name);
            syncFavPill.run();
            bounceView(favToggle, 0.88f, 2.0f, 240);
        });
        topBar.addView(favToggle);
        body.addView(topBar);

        // Compact header with face name and collection badge
        LinearLayout titleRow = new LinearLayout(this);
        titleRow.setGravity(Gravity.CENTER_VERTICAL);
        titleRow.setPadding(dp(2), 0, dp(2), dp(12));

        TextView title = label(name, 30, TEXT);
        title.setTypeface(null, Typeface.BOLD);
        titleRow.addView(title, new LinearLayout.LayoutParams(0, -2, 1));

        TextView badge = label(String.format(Locale.ROOT, "%02d · %s", index + 1, collections[index / 3].toUpperCase(Locale.ROOT)), 10, MINT);
        badge.setTypeface(null, Typeface.BOLD);
        badge.setLetterSpacing(0.06f);
        badge.setPadding(dp(10), dp(6), dp(10), dp(6));
        badge.setBackground(borderedShape(CARD, 14, 1, BORDER));
        titleRow.addView(badge);
        body.addView(titleRow);

        // Watch5 Pro hero showcase stage
        Watch5ProPreview hero = watchPreview(name, Watch5ProPreview.Mode.FULL);
        LinearLayout frame = new LinearLayout(this);
        frame.setOrientation(LinearLayout.VERTICAL);
        frame.setGravity(Gravity.CENTER);
        frame.setPadding(dp(10), dp(10), dp(10), dp(10));
        frame.setBackground(borderedShape(STAGE, 24, 1, BORDER));
        frame.addView(hero);
        LinearLayout.LayoutParams frameParams = new LinearLayout.LayoutParams(-1, -2);
        frameParams.setMargins(0, 0, 0, dp(8));
        body.addView(frame, frameParams);

        TextView note = label("Galaxy Watch5 Pro · illustrative preview", 12, MUTED);
        note.setGravity(Gravity.CENTER);
        note.setPadding(0, 0, 0, dp(16));
        body.addView(note);

        // Horizontal 3-column Appearance selector (above the fold)
        LinearLayout choicesRow = new LinearLayout(this);
        choicesRow.setOrientation(LinearLayout.HORIZONTAL);
        String[] labels = {"Original", "Gold · Bold", "Ice · Compact"};
        String[] values = {"", "_gold", "_ice"};
        int[] swatches = {0xffeef4f0, 0xffe8c47a, 0xff78e2ff};
        LinearLayout[] pillCards = new LinearLayout[3];
        TextView[] pillLabels = new TextView[3];
        final boolean[] firstBind = {true};

        for (int i = 0; i < 3; i++) {
            final int choice = i;
            LinearLayout pill = new LinearLayout(this);
            pill.setOrientation(LinearLayout.VERTICAL);
            pill.setGravity(Gravity.CENTER);
            pill.setPadding(dp(8), dp(12), dp(8), dp(12));
            pill.setClickable(true);
            attachPressScale(pill, 0.96f);

            View swatch = new View(this);
            swatch.setBackground(borderedShape(swatches[i], 10, 1, 0x55ffffff));
            LinearLayout.LayoutParams swatchParams = new LinearLayout.LayoutParams(dp(20), dp(20));
            swatchParams.setMargins(0, 0, 0, dp(7));
            pill.addView(swatch, swatchParams);

            TextView pillText = label(labels[i], 12, TEXT);
            pillText.setGravity(Gravity.CENTER);
            pillText.setSingleLine(true);
            pill.addView(pillText);

            pillCards[i] = pill;
            pillLabels[i] = pillText;

            LinearLayout.LayoutParams colParams = new LinearLayout.LayoutParams(0, -2, 1);
            if (i < 2) colParams.setMargins(0, 0, dp(8), 0);
            choicesRow.addView(pill, colParams);

            pill.setOnClickListener(v -> {
                suffix[0] = values[choice];
                Drawable next = loadAssetDrawable("looks/" + name.toLowerCase(Locale.ROOT) + suffix[0] + ".png");
                if (next != null) {
                    hero.setFaceDrawable(next, !firstBind[0]);
                }
                firstBind[0] = false;
                for (int j = 0; j < pillCards.length; j++) {
                    boolean selected = (j == choice);
                    pillCards[j].setBackground(selected
                        ? rippleBackground(CARD_SELECTED, 16, 1, MINT, RIPPLE_LIGHT)
                        : rippleBackground(CARD, 16, 1, BORDER, RIPPLE_LIGHT));
                    pillLabels[j].setTextColor(selected ? MINT : TEXT);
                    pillLabels[j].setTypeface(null, selected ? Typeface.BOLD : Typeface.NORMAL);
                }
                if (!firstBind[0]) {
                    bounceView(pillCards[choice], 0.96f, 1.5f, 180);
                }
            });
        }
        pillCards[0].performClick();
        LinearLayout.LayoutParams choicesParams = new LinearLayout.LayoutParams(-1, -2);
        choicesParams.setMargins(0, 0, 0, dp(14));
        body.addView(choicesRow, choicesParams);

        // Primary CTA right below appearance choices
        TextView send = action("Send to watch");
        activeSendButton = send;
        setSendingState(sending);
        send.setOnClickListener(v -> sendFace(name + suffix[0]));
        LinearLayout.LayoutParams sendParams = new LinearLayout.LayoutParams(-1, -2);
        sendParams.setMargins(0, 0, 0, dp(16));
        body.addView(send, sendParams);

        // Secondary Complications & setup info card
        LinearLayout infoCard = new LinearLayout(this);
        infoCard.setOrientation(LinearLayout.VERTICAL);
        infoCard.setPadding(dp(16), dp(16), dp(16), dp(16));
        infoCard.setBackground(borderedShape(CARD, 20, 1, BORDER));

        TextView complications = label("Complications & setup", 16, TEXT);
        complications.setTypeface(null, Typeface.BOLD);
        infoCard.addView(complications);

        TextView compGuide = label(
            "Choose providers for the date, battery, and other slots in the watch editor after installation. "
                + "If the sent face is not active automatically, select Quiet Faces on the watch.",
            13,
            MUTED
        );
        compGuide.setPadding(0, dp(6), 0, dp(12));
        infoCard.addView(compGuide);

        TextView wearable = label("Open Galaxy Wearable  →", 14, MINT);
        wearable.setTypeface(null, Typeface.BOLD);
        wearable.setPadding(0, dp(2), 0, dp(2));
        wearable.setOnClickListener(v -> openWearable());
        infoCard.addView(wearable);

        body.addView(infoCard);

        page.addView(body);
        detailView = page;
        page.setAlpha(0f);
        page.setTranslationY(dp(28));
        appContainer.addView(page, new FrameLayout.LayoutParams(-1, -1));
        page.requestApplyInsets();

        galleryView.animate().cancel();
        galleryView.animate()
            .scaleX(0.97f)
            .scaleY(0.97f)
            .alpha(0.55f)
            .setDuration(220)
            .setInterpolator(new DecelerateInterpolator(1.6f))
            .start();

        page.animate()
            .alpha(1f)
            .translationY(0f)
            .setDuration(260)
            .setInterpolator(new DecelerateInterpolator(2.0f))
            .start();

        hero.setScaleX(0.92f);
        hero.setScaleY(0.92f);
        hero.setAlpha(0.4f);
        hero.animate()
            .scaleX(1f)
            .scaleY(1f)
            .alpha(1f)
            .setDuration(320)
            .setInterpolator(new DecelerateInterpolator(2.2f))
            .start();
    }
}
