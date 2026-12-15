package com.nodex.kirbyport;

import android.app.Activity;
import android.os.Bundle;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.graphics.Typeface;
import android.view.View;
import android.view.Window;
import android.view.WindowManager;

public final class MainActivity extends Activity {
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        requestWindowFeature(Window.FEATURE_NO_TITLE);
        getWindow().setFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN,
                WindowManager.LayoutParams.FLAG_FULLSCREEN);
        setContentView(new PortScreen(this));
    }

    private static final class PortScreen extends View {
        private final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
        PortScreen(android.content.Context context) { super(context); }

        @Override protected void onDraw(Canvas c) {
            super.onDraw(c);
            float w = getWidth(), h = getHeight();
            c.drawColor(0xFF111827);

            p.setColor(0xFF202C43);
            c.drawRoundRect(w * .07f, h * .08f, w * .93f, h * .82f, 28, 28, p);

            p.setColor(0xFFFFFFFF);
            p.setTypeface(Typeface.create("sans-serif-black", Typeface.BOLD));
            p.setTextAlign(Paint.Align.CENTER);
            p.setTextSize(Math.max(24, h * .075f));
            c.drawText("KIRBY SUPER STAR ULTRA", w / 2f, h * .27f, p);

            p.setColor(0xFF9FB2D0);
            p.setTypeface(Typeface.create("sans-serif", Typeface.NORMAL));
            p.setTextSize(Math.max(14, h * .032f));
            c.drawText("ANDROID PORT • DEVELOPMENT BUILD", w / 2f, h * .36f, p);

            p.setColor(0xFFFFD166);
            p.setTextSize(Math.max(16, h * .042f));
            c.drawText("ENGINE NOT IMPLEMENTED YET", w / 2f, h * .53f, p);

            p.setColor(0xFFCBD5E1);
            p.setTextSize(Math.max(12, h * .026f));
            c.drawText("This APK verifies the Android project and build pipeline.", w / 2f, h * .62f, p);
            c.drawText("It does not contain the Nintendo DS game.", w / 2f, h * .68f, p);

            p.setColor(0xFF334155);
            c.drawRoundRect(w * .37f, h * .88f, w * .63f, h * .95f, 16, 16, p);
            p.setColor(0xFFFFFFFF);
            p.setTextSize(Math.max(12, h * .026f));
            c.drawText("BUILD 0.1.0", w / 2f, h * .925f, p);
        }
    }
}
