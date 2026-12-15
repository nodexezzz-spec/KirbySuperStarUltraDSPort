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
    static {
        System.loadLibrary("kirby_engine");
    }

    private static native String nativeGetStatus();
    private static native int nativeGetEngineVersion();

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        requestWindowFeature(Window.FEATURE_NO_TITLE);
        getWindow().setFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN,
                WindowManager.LayoutParams.FLAG_FULLSCREEN);
        setContentView(new PortScreen(this));
    }

    private final class PortScreen extends View {
        private final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
        PortScreen(android.content.Context context) { super(context); }

        @Override protected void onDraw(Canvas c) {
            super.onDraw(c);
            float w = getWidth(), h = getHeight();
            c.drawColor(0xFF101522);

            p.setColor(0xFF202C43);
            c.drawRoundRect(w * .06f, h * .08f, w * .94f, h * .88f, 28, 28, p);

            p.setColor(0xFFFFFFFF);
            p.setTypeface(Typeface.create("sans-serif-black", Typeface.BOLD));
            p.setTextAlign(Paint.Align.CENTER);
            p.setTextSize(Math.max(24, h * .065f));
            c.drawText("KIRBY — NATIVE PORT", w / 2f, h * .22f, p);

            p.setColor(0xFFFFD166);
            p.setTextSize(Math.max(16, h * .035f));
            c.drawText("Motor C++ conectado · v" + nativeGetEngineVersion(),
                    w / 2f, h * .32f, p);

            p.setColor(0xFFE2E8F0);
            p.setTypeface(Typeface.create("sans-serif", Typeface.NORMAL));
            p.setTextSize(Math.max(12, h * .024f));
            String[] lines = nativeGetStatus().split("\\n");
            float y = h * .46f;
            for (String line : lines) {
                c.drawText(line, w / 2f, y, p);
                y += h * .055f;
            }
            p.setColor(0xFF9FB2D0);
            p.setTextSize(Math.max(11, h * .021f));
            c.drawText("Base de desarrollo; el juego y su menu aun no estan implementados.",
                    w / 2f, h * .82f, p);
        }
    }
}
