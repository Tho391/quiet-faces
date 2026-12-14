package dev.quietfaces.phone;

import android.animation.ValueAnimator;
import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.LinearGradient;
import android.graphics.Outline;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.RadialGradient;
import android.graphics.RectF;
import android.graphics.Shader;
import android.graphics.drawable.Drawable;
import android.view.Gravity;
import android.view.View;
import android.view.ViewOutlineProvider;
import android.view.animation.DecelerateInterpolator;
import android.widget.FrameLayout;
import android.widget.ImageView;

/**
 * Renders a circular watch face inside a Galaxy Watch5 Pro Black Titanium hardware skin.
 */
public class Watch5ProPreview extends FrameLayout {
    public enum Mode {
        COMPACT,
        FULL
    }

    private final Mode mode;
    private final ImageView backScreenView;
    private final ImageView screenView;
    private final int screenSizePx;

    private final Paint ambientShadowPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint bandPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint bandSeamPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint bandSeamHighlightPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint bandEdgePaint = new Paint(Paint.ANTI_ALIAS_FLAG);

    private final Paint lugPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint lugHighlightPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint lugInnerSeamPaint = new Paint(Paint.ANTI_ALIAS_FLAG);

    private final Paint buttonBodyPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint buttonRedAccentPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint buttonEdgePaint = new Paint(Paint.ANTI_ALIAS_FLAG);

    private final Paint outerBezelPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint outerRimHighlightPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint innerSlopePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint chamferPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint amoledBorderPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint glassGlarePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint sheenPaint = new Paint(Paint.ANTI_ALIAS_FLAG);

    private final Path topBandPath = new Path();
    private final Path bottomBandPath = new Path();
    private final Path topSeamPath = new Path();
    private final Path bottomSeamPath = new Path();

    private final Path lugTopLeftPath = new Path();
    private final Path lugTopRightPath = new Path();
    private final Path lugBottomLeftPath = new Path();
    private final Path lugBottomRightPath = new Path();
    private final Path glarePath = new Path();
    private final Path screenClipPath = new Path();

    private final RectF buttonRect = new RectF();
    private final RectF redStripRect = new RectF();
    private final RectF screenRect = new RectF();

    private ValueAnimator sheenAnimator;
    private float sheenProgress = -1f;

    private float cx;
    private float cy;
    private float outerRadius;
    private float slopeRadius;
    private float screenRadius;
    private float buttonCornerRadius;

    public Watch5ProPreview(Context context, Mode mode) {
        super(context);
        this.mode = mode;
        setWillNotDraw(false);
        setClipChildren(false);
        setClipToPadding(false);

        int widthDp = mode == Mode.FULL ? 286 : 108;
        int heightDp = mode == Mode.FULL ? 348 : 108;
        int screenDp = mode == Mode.FULL ? 204 : 84;
        this.screenSizePx = dp(screenDp);

        setLayoutParams(new LayoutParams(dp(widthDp), dp(heightDp)));

        ViewOutlineProvider ovalOutline = new ViewOutlineProvider() {
            @Override
            public void getOutline(View view, Outline outline) {
                outline.setOval(0, 0, view.getWidth(), view.getHeight());
            }
        };

        backScreenView = new ImageView(context);
        backScreenView.setScaleType(ImageView.ScaleType.CENTER_CROP);
        backScreenView.setBackgroundColor(Color.BLACK);
        backScreenView.setOutlineProvider(ovalOutline);
        backScreenView.setClipToOutline(true);
        addView(backScreenView, new LayoutParams(screenSizePx, screenSizePx, Gravity.CENTER));

        screenView = new ImageView(context);
        screenView.setScaleType(ImageView.ScaleType.CENTER_CROP);
        screenView.setBackgroundColor(Color.BLACK);
        screenView.setOutlineProvider(ovalOutline);
        screenView.setClipToOutline(true);
        addView(screenView, new LayoutParams(screenSizePx, screenSizePx, Gravity.CENTER));

        bandSeamPaint.setColor(0xff171719);

        bandSeamHighlightPaint.setStyle(Paint.Style.STROKE);
        bandSeamHighlightPaint.setStrokeWidth(dpF(0.9f));
        bandSeamHighlightPaint.setColor(0x553e3e42);

        bandEdgePaint.setStyle(Paint.Style.STROKE);
        bandEdgePaint.setStrokeWidth(dpF(0.9f));
        bandEdgePaint.setColor(0x553b3b3e);

        lugHighlightPaint.setStyle(Paint.Style.STROKE);
        lugHighlightPaint.setStrokeWidth(dpF(1.0f));
        lugHighlightPaint.setColor(0x66565659);

        lugInnerSeamPaint.setStyle(Paint.Style.STROKE);
        lugInnerSeamPaint.setStrokeWidth(dpF(1.4f));
        lugInnerSeamPaint.setColor(0xff0d0d0f);

        buttonRedAccentPaint.setColor(0xffc23228);

        buttonEdgePaint.setStyle(Paint.Style.STROKE);
        buttonEdgePaint.setStrokeWidth(dpF(mode == Mode.FULL ? 0.9f : 0.6f));
        buttonEdgePaint.setColor(0x66525255);

        outerRimHighlightPaint.setStyle(Paint.Style.STROKE);
        outerRimHighlightPaint.setStrokeWidth(dpF(mode == Mode.FULL ? 1.1f : 0.7f));
        outerRimHighlightPaint.setColor(0x555e5e62);

        chamferPaint.setStyle(Paint.Style.STROKE);
        chamferPaint.setStrokeWidth(dpF(mode == Mode.FULL ? 1.1f : 0.7f));
        chamferPaint.setColor(0x55646468);

        amoledBorderPaint.setColor(Color.BLACK);
    }

    public void setFaceDrawable(Drawable drawable, boolean animate) {
        screenView.animate().cancel();
        if (!animate) {
            backScreenView.setImageDrawable(null);
            screenView.setAlpha(1f);
            screenView.setScaleX(1f);
            screenView.setScaleY(1f);
            screenView.setImageDrawable(drawable);
            return;
        }
        Drawable previous = screenView.getDrawable();
        if (previous != null) {
            backScreenView.setImageDrawable(previous);
        }
        screenView.setImageDrawable(drawable);
        screenView.setAlpha(0f);
        screenView.setScaleX(0.96f);
        screenView.setScaleY(0.96f);
        screenView.animate()
            .alpha(1f)
            .scaleX(1f)
            .scaleY(1f)
            .setDuration(240)
            .setInterpolator(new DecelerateInterpolator(1.8f))
            .withEndAction(() -> backScreenView.setImageDrawable(null))
            .start();

        if (mode == Mode.FULL) {
            animate().cancel();
            setScaleX(1.02f);
            setScaleY(1.02f);
            animate().scaleX(1f).scaleY(1f).setDuration(260).setInterpolator(new DecelerateInterpolator(1.8f)).start();
            triggerGlassSheen();
        }
    }

    private void triggerGlassSheen() {
        if (sheenAnimator != null) {
            sheenAnimator.cancel();
        }
        sheenAnimator = ValueAnimator.ofFloat(0f, 1f);
        sheenAnimator.setDuration(420);
        sheenAnimator.setInterpolator(new DecelerateInterpolator(1.5f));
        sheenAnimator.addUpdateListener(anim -> {
            sheenProgress = (float) anim.getAnimatedValue();
            invalidate();
        });
        sheenAnimator.addListener(new android.animation.AnimatorListenerAdapter() {
            @Override
            public void onAnimationEnd(android.animation.Animator animation) {
                sheenProgress = -1f;
                invalidate();
            }
        });
        sheenAnimator.start();
    }

    @Override
    protected void onDetachedFromWindow() {
        if (sheenAnimator != null) {
            sheenAnimator.cancel();
            sheenAnimator = null;
        }
        super.onDetachedFromWindow();
    }

    public void setFaceContentDescription(String desc) {
        screenView.setContentDescription(desc);
    }

    private int dp(float value) {
        return (int) (value * getResources().getDisplayMetrics().density + 0.5f);
    }

    private float dpF(float value) {
        return value * getResources().getDisplayMetrics().density;
    }

    @Override
    protected void onSizeChanged(int w, int h, int oldw, int oldh) {
        super.onSizeChanged(w, h, oldw, oldh);
        if (w <= 0 || h <= 0) return;

        cx = w / 2f;
        cy = h / 2f;
        screenRadius = screenSizePx / 2f;

        float amoledMargin = dpF(mode == Mode.FULL ? 3.5f : 2.0f);
        float slopeWidth = dpF(mode == Mode.FULL ? 9.0f : 3.8f);
        float rimWidth = dpF(mode == Mode.FULL ? 7.5f : 3.4f);

        slopeRadius = screenRadius + amoledMargin + slopeWidth;
        outerRadius = slopeRadius + rimWidth;

        screenRect.set(cx - screenRadius, cy - screenRadius, cx + screenRadius, cy + screenRadius);
        screenClipPath.reset();
        screenClipPath.addCircle(cx, cy, screenRadius, Path.Direction.CW);

        float sheenBand = screenRadius * 0.55f;
        sheenPaint.setShader(new LinearGradient(
                -sheenBand, -sheenBand, sheenBand, sheenBand,
                new int[]{0x00ffffff, 0x18ffffff, 0x00ffffff},
                new float[]{0f, 0.5f, 1f},
                Shader.TileMode.CLAMP
        ));

        // Soft studio ambient shadow behind watch case
        ambientShadowPaint.setShader(new RadialGradient(
                cx, cy + dpF(mode == Mode.FULL ? 6f : 2f), outerRadius * 1.24f,
                new int[]{0x88000000, 0x33000000, 0x00000000},
                new float[]{0.62f, 0.86f, 1f},
                Shader.TileMode.CLAMP
        ));

        // Matte Black Titanium outer rim (neutral warm charcoal)
        outerBezelPaint.setShader(new LinearGradient(
                cx - outerRadius, cy - outerRadius, cx + outerRadius, cy + outerRadius,
                new int[]{0xff4a4a4c, 0xff29292b, 0xff171719},
                new float[]{0f, 0.5f, 1f},
                Shader.TileMode.CLAMP
        ));

        // Concave sloped inner bezel wall (inverted directional shading)
        innerSlopePaint.setShader(new LinearGradient(
                cx - slopeRadius, cy - slopeRadius, cx + slopeRadius, cy + slopeRadius,
                new int[]{0xff18181a, 0xff2b2b2d, 0xff3c3c3e},
                new float[]{0f, 0.55f, 1f},
                Shader.TileMode.CLAMP
        ));

        // Ultra-subtle upper-left sapphire glass crescent reflection
        glarePath.reset();
        glarePath.addArc(screenRect, 198f, 92f);
        glarePath.arcTo(
                cx - screenRadius * 0.92f, cy - screenRadius * 0.72f,
                cx + screenRadius * 0.92f, cy + screenRadius * 1.12f,
                290f, -92f, false
        );
        glarePath.close();
        glassGlarePaint.setShader(new LinearGradient(
                cx - screenRadius, cy - screenRadius, cx, cy,
                new int[]{0x10ffffff, 0x04ffffff, 0x00ffffff},
                new float[]{0f, 0.55f, 1f},
                Shader.TileMode.CLAMP
        ));

        // Tangential low-profile side buttons (rotated around (cx, cy) by +/-27 deg)
        float btnOverlap = outerRadius * 0.045f;
        float btnProtrude = outerRadius * 0.046f;
        float btnHalfH = outerRadius * 0.19f;
        buttonCornerRadius = dpF(mode == Mode.FULL ? 3.5f : 1.6f);

        buttonRect.set(
                cx + outerRadius - btnOverlap,
                cy - btnHalfH,
                cx + outerRadius + btnProtrude,
                cy + btnHalfH
        );

        float stripThickness = dpF(mode == Mode.FULL ? 2.6f : 1.2f);
        float stripPadY = dpF(mode == Mode.FULL ? 2.2f : 1.0f);
        redStripRect.set(
                buttonRect.right - stripThickness,
                buttonRect.top + stripPadY,
                buttonRect.right,
                buttonRect.bottom - stripPadY
        );

        buttonBodyPaint.setShader(new LinearGradient(
                buttonRect.left, buttonRect.top, buttonRect.right, buttonRect.bottom,
                new int[]{0xff3a3a3d, 0xff262628, 0xff19191b},
                null, Shader.TileMode.CLAMP
        ));

        if (mode == Mode.FULL) {
            buildBandAndLugs(h);
        }
    }

    private void buildBandAndLugs(int viewHeight) {
        float r = outerRadius;
        float strapTopY = dpF(8f);
        float strapBottomY = viewHeight - dpF(8f);

        // Strap widths matched to reference Watch5 Pro D-Buckle Sport Band
        float bandAtLugHalfW = r * 0.49f;
        float bandAtEndHalfW = r * 0.43f;
        float bandCurveY = r * 1.16f;

        // Top curved gapless sport band
        topBandPath.reset();
        topBandPath.moveTo(cx - bandAtLugHalfW, cy - r * 0.85f);
        topBandPath.lineTo(cx - bandAtLugHalfW, cy - bandCurveY);
        topBandPath.cubicTo(
                cx - bandAtLugHalfW, cy - bandCurveY - r * 0.16f,
                cx - bandAtEndHalfW, strapTopY + r * 0.14f,
                cx - bandAtEndHalfW + dpF(5f), strapTopY
        );
        topBandPath.quadTo(cx, strapTopY - dpF(3f), cx + bandAtEndHalfW - dpF(5f), strapTopY);
        topBandPath.cubicTo(
                cx + bandAtEndHalfW, strapTopY + r * 0.14f,
                cx + bandAtLugHalfW, cy - bandCurveY - r * 0.16f,
                cx + bandAtLugHalfW, cy - bandCurveY
        );
        topBandPath.lineTo(cx + bandAtLugHalfW, cy - r * 0.85f);
        topBandPath.close();

        // Bottom curved gapless sport band
        bottomBandPath.reset();
        bottomBandPath.moveTo(cx - bandAtLugHalfW, cy + r * 0.85f);
        bottomBandPath.lineTo(cx - bandAtLugHalfW, cy + bandCurveY);
        bottomBandPath.cubicTo(
                cx - bandAtLugHalfW, cy + bandCurveY + r * 0.16f,
                cx - bandAtEndHalfW, strapBottomY - r * 0.14f,
                cx - bandAtEndHalfW + dpF(5f), strapBottomY
        );
        bottomBandPath.quadTo(cx, strapBottomY + dpF(3f), cx + bandAtEndHalfW - dpF(5f), strapBottomY);
        bottomBandPath.cubicTo(
                cx + bandAtEndHalfW, strapBottomY - r * 0.14f,
                cx + bandAtLugHalfW, cy + bandCurveY + r * 0.16f,
                cx + bandAtLugHalfW, cy + bandCurveY
        );
        bottomBandPath.lineTo(cx + bandAtLugHalfW, cy + r * 0.85f);
        bottomBandPath.close();

        // Vertical center recessed seam on top and bottom straps
        float seamHalfW = dpF(2.8f);
        topSeamPath.reset();
        topSeamPath.addRect(cx - seamHalfW, strapTopY - dpF(1f), cx + seamHalfW, cy - r * 0.90f, Path.Direction.CW);

        bottomSeamPath.reset();
        bottomSeamPath.addRect(cx - seamHalfW, cy + r * 0.90f, cx + seamHalfW, strapBottomY + dpF(1f), Path.Direction.CW);

        bandPaint.setShader(new LinearGradient(
                cx - bandAtLugHalfW, 0, cx + bandAtLugHalfW, 0,
                new int[]{0xff1d1d1f, 0xff2f2f32, 0xff29292b, 0xff2f2f32, 0xff1d1d1f},
                new float[]{0f, 0.25f, 0.5f, 0.75f, 1f},
                Shader.TileMode.CLAMP
        ));

        // Four sculpted curved Black Titanium lugs flanking the strap
        buildLug(lugTopLeftPath, -1f, -1f, r);
        buildLug(lugTopRightPath, 1f, -1f, r);
        buildLug(lugBottomLeftPath, -1f, 1f, r);
        buildLug(lugBottomRightPath, 1f, 1f, r);

        lugPaint.setShader(new LinearGradient(
                cx - r, cy - r * 1.25f, cx + r, cy + r * 1.25f,
                new int[]{0xff444447, 0xff29292b, 0xff18181a},
                new float[]{0f, 0.5f, 1f},
                Shader.TileMode.CLAMP
        ));
    }

    private void buildLug(Path path, float sx, float sy, float r) {
        path.reset();
        // Start on the outer case flank
        path.moveTo(cx + sx * r * 0.84f, cy + sy * r * 0.52f);
        // Sweep upward/downward along the sculpted outer lug curve to the beveled tip
        path.cubicTo(
                cx + sx * r * 0.67f, cy + sy * r * 0.88f,
                cx + sx * r * 0.61f, cy + sy * r * 1.07f,
                cx + sx * r * 0.57f, cy + sy * r * 1.19f
        );
        // Beveled lug tip
        path.lineTo(cx + sx * r * 0.49f, cy + sy * r * 1.21f);
        // Inner edge hugging the sport band back into the circular case
        path.cubicTo(
                cx + sx * r * 0.49f, cy + sy * r * 1.06f,
                cx + sx * r * 0.51f, cy + sy * r * 0.96f,
                cx + sx * r * 0.47f, cy + sy * r * 0.86f
        );
        // Close inside the case perimeter
        path.lineTo(cx + sx * r * 0.66f, cy + sy * r * 0.66f);
        path.close();
    }

    private void drawTangentialButton(Canvas canvas, float angleDeg, boolean withRedAccent) {
        canvas.save();
        canvas.rotate(angleDeg, cx, cy);
        canvas.drawRoundRect(buttonRect, buttonCornerRadius, buttonCornerRadius, buttonBodyPaint);
        if (withRedAccent) {
            canvas.drawRoundRect(redStripRect, buttonCornerRadius * 0.5f, buttonCornerRadius * 0.5f, buttonRedAccentPaint);
        }
        canvas.drawRoundRect(buttonRect, buttonCornerRadius, buttonCornerRadius, buttonEdgePaint);
        canvas.restore();
    }

    @Override
    protected void onDraw(Canvas canvas) {
        super.onDraw(canvas);
        if (outerRadius <= 0f) return;

        // 1. Ambient backdrop shadow
        canvas.drawCircle(cx, cy + dpF(mode == Mode.FULL ? 6f : 2f), outerRadius * 1.24f, ambientShadowPaint);

        // 2. Curved gapless sport band + vertical center seam + sculpted split titanium lugs
        if (mode == Mode.FULL) {
            canvas.drawPath(topBandPath, bandPaint);
            canvas.drawPath(topSeamPath, bandSeamPaint);
            canvas.drawPath(topSeamPath, bandSeamHighlightPaint);
            canvas.drawPath(topBandPath, bandEdgePaint);

            canvas.drawPath(bottomBandPath, bandPaint);
            canvas.drawPath(bottomSeamPath, bandSeamPaint);
            canvas.drawPath(bottomSeamPath, bandSeamHighlightPaint);
            canvas.drawPath(bottomBandPath, bandEdgePaint);

            drawLugPath(canvas, lugTopLeftPath);
            drawLugPath(canvas, lugTopRightPath);
            drawLugPath(canvas, lugBottomLeftPath);
            drawLugPath(canvas, lugBottomRightPath);
        }

        // 3. Tangential side buttons at 2 o'clock (-27 deg, red Home accent) and 4 o'clock (+27 deg)
        drawTangentialButton(canvas, -27f, true);
        drawTangentialButton(canvas, 27f, false);

        // 4. Outer Black Titanium circular bezel
        canvas.drawCircle(cx, cy, outerRadius, outerBezelPaint);
        canvas.drawCircle(cx, cy, outerRadius, outerRimHighlightPaint);

        // 5. Concave sloped inner bezel + crisp chamfer
        canvas.drawCircle(cx, cy, slopeRadius, innerSlopePaint);
        canvas.drawCircle(cx, cy, slopeRadius, chamferPaint);

        // 6. Pure black AMOLED glass border behind circular ImageView
        float amoledRadius = screenRadius + dpF(mode == Mode.FULL ? 3.5f : 2.0f);
        canvas.drawCircle(cx, cy, amoledRadius, amoledBorderPaint);
    }

    private void drawLugPath(Canvas canvas, Path path) {
        canvas.drawPath(path, lugInnerSeamPaint);
        canvas.drawPath(path, lugPaint);
        canvas.drawPath(path, lugHighlightPaint);
    }

    @Override
    protected void dispatchDraw(Canvas canvas) {
        super.dispatchDraw(canvas);
        if (screenRadius > 0f) {
            canvas.drawPath(glarePath, glassGlarePaint);
            if (sheenProgress >= 0f) {
                float span = screenRadius * 2.6f;
                float offset = -span * 0.5f + span * sheenProgress;
                canvas.save();
                canvas.clipPath(screenClipPath);
                canvas.translate(cx + offset, cy + offset);
                canvas.drawRect(-screenRadius * 2f, -screenRadius * 2f, screenRadius * 2f, screenRadius * 2f, sheenPaint);
                canvas.restore();
            }
        }
    }
}
