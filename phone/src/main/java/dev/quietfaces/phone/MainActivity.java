package dev.quietfaces.phone;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.Outline;
import android.view.ViewOutlineProvider;
import android.graphics.drawable.Drawable;
import android.graphics.drawable.GradientDrawable;
import android.os.Bundle;
import android.os.Build;
import android.window.OnBackInvokedDispatcher;
import android.annotation.SuppressLint;
import android.text.Editable;
import android.text.TextWatcher;
import android.view.Gravity;
import android.view.View;
import android.view.inputmethod.EditorInfo;
import android.widget.*;
import com.google.android.gms.wearable.Wearable;
import com.google.android.gms.wearable.MessageClient;
import com.google.android.gms.wearable.MessageEvent;
import java.nio.charset.StandardCharsets;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.util.ArrayList;
import java.util.Locale;

public class MainActivity extends Activity {
    private static final int BG=0xff0b1114, CARD=0xff172227, TEXT=0xfff1f6f2, MUTED=0xffa8bdba, MINT=0xffb9f0d0;
    private final String[] collections={"Everyday","Energy & Endurance","Health & Activity","Outdoor & Lifestyle","Technology & Utility","Art & Personality","Emotion","Avant-garde","Life & Time","Prestige"};
    private final ArrayList<String> names=new ArrayList<>();
    private LinearLayout results, filters;
    private String query="", collection="All";
    private TextView count;
    private View galleryView;
    private boolean detailOpen;
    private boolean sending;
    private int requestNumber;
    private final MessageClient.OnMessageReceivedListener messages = event -> {
        if (event.getPath().equals("/quietfaces/result")) {
            sending = false;
            String result = new String(event.getData(), StandardCharsets.UTF_8);
            runOnUiThread(() -> new AlertDialog.Builder(this).setTitle("Watch update").setMessage(result).setPositiveButton("OK", null).show());
        }
    };
    @Override protected void onStart() { super.onStart(); Wearable.getMessageClient(this).addListener(messages); }
    @Override protected void onStop() { Wearable.getMessageClient(this).removeListener(messages); super.onStop(); }
    private void sendFace(String name) {
        if (sending) return;
        sending = true;
        final int request = ++requestNumber;
        Toast.makeText(this, "Connecting to your watch…", Toast.LENGTH_SHORT).show();
        Wearable.getNodeClient(this).getConnectedNodes().addOnSuccessListener(nodes -> {
            if (nodes.size() != 1) {
                sending = false;
                new AlertDialog.Builder(this).setMessage(nodes.isEmpty() ? "No watch is connected. Connect your watch and ensure the Quiet Faces watch companion is installed." : "More than one watch is connected. Connect only the watch you want to update.").setPositiveButton("OK", null).show();
                return;
            }
            Wearable.getMessageClient(this).sendMessage(nodes.get(0).getId(), "/quietfaces/install", name.toLowerCase(Locale.ROOT).getBytes(StandardCharsets.UTF_8))
                .addOnSuccessListener(id -> Toast.makeText(this, "Request sent to watch", Toast.LENGTH_SHORT).show())
                .addOnFailureListener(e -> { sending = false; new AlertDialog.Builder(this).setMessage("Unable to reach the watch: " + e.getMessage()).setPositiveButton("OK",null).show(); });
            new android.os.Handler(getMainLooper()).postDelayed(() -> {
                if (sending && request == requestNumber) { sending = false; new AlertDialog.Builder(this).setMessage("No response from the watch. Check that the Quiet Faces watch companion is installed and connected.").setPositiveButton("OK",null).show(); }
            }, 45000);
        }).addOnFailureListener(e -> { sending = false; Toast.makeText(this, "Could not find watch: " + e.getMessage(), Toast.LENGTH_LONG).show(); });
    }
    private int dp(float value){return (int)(value*getResources().getDisplayMetrics().density+.5f);}
    private TextView label(String value,int size,int color){TextView t=new TextView(this); t.setText(value);t.setTextSize(size);t.setTextColor(color);return t;}
    private GradientDrawable shape(int color,int radius){GradientDrawable d=new GradientDrawable();d.setColor(color);d.setCornerRadius(dp(radius));return d;}
    private TextView action(String title){
        TextView b=label(title,14,0xff10251b);b.setTypeface(null,Typeface.BOLD);b.setGravity(Gravity.CENTER);
        b.setPadding(dp(16),dp(13),dp(16),dp(13));b.setBackground(shape(MINT,24));b.setClickable(true);
        return b;
    }
    private ImageView preview(String name,int size){
        ImageView image=new ImageView(this);
        try { image.setImageDrawable(Drawable.createFromStream(getAssets().open("faces/"+name.toLowerCase(Locale.ROOT)+".png"),null)); }
        catch (Exception ignored) {image.setContentDescription("Preview unavailable");}
        image.setContentDescription(name+" watch face preview");
        image.setScaleType(ImageView.ScaleType.CENTER_CROP);
        image.setOutlineProvider(new ViewOutlineProvider() {
            @Override public void getOutline(View view, Outline outline) {
                outline.setOval(0, 0, view.getWidth(), view.getHeight());
            }
        });
        image.setClipToOutline(true);
        image.setLayoutParams(new LinearLayout.LayoutParams(dp(size),dp(size)));return image;
    }
    private boolean favorite(String name){return getPreferences(MODE_PRIVATE).getBoolean("favorite_"+name,false);}
    private void openWearable(){
        Intent launch=getPackageManager().getLaunchIntentForPackage("com.samsung.android.app.watchmanager");
        if(launch!=null) startActivity(launch);
        else new AlertDialog.Builder(this).setMessage("Open Galaxy Wearable from your phone’s app list.").setPositiveButton("OK",null).show();
    }
    @Override public void onCreate(Bundle state){
        super.onCreate(state);
        if (Build.VERSION.SDK_INT >= 33) {
            getOnBackInvokedDispatcher().registerOnBackInvokedCallback(
                OnBackInvokedDispatcher.PRIORITY_DEFAULT,
                () -> { if (detailOpen) closeDetail(); else finish(); });
        }
        getWindow().setStatusBarColor(BG);getWindow().setNavigationBarColor(BG);
        try(BufferedReader reader=new BufferedReader(new InputStreamReader(getAssets().open("names.txt")))){
            String line;while((line=reader.readLine())!=null)names.add(line);
        }catch(Exception ignored){}
        ScrollView scroll=new ScrollView(this);scroll.setFillViewport(true);scroll.setBackgroundColor(BG);
        LinearLayout root=new LinearLayout(this);root.setOrientation(LinearLayout.VERTICAL);root.setPadding(dp(20),dp(26),dp(20),dp(36));
        TextView eyebrow=label("THE WATCH FACE COLLECTION",11,MINT);eyebrow.setLetterSpacing(.12f);eyebrow.setTypeface(null,Typeface.BOLD);root.addView(eyebrow);
        TextView title=label("Quiet Faces",36,TEXT);title.setTypeface(null,Typeface.BOLD);root.addView(title);
        TextView subtitle=label("Find a face for every moment.",16,MUTED);subtitle.setPadding(0,dp(3),0,dp(20));root.addView(subtitle);
        LinearLayout hero=new LinearLayout(this);hero.setOrientation(LinearLayout.VERTICAL);hero.setPadding(dp(18),dp(18),dp(18),dp(18));hero.setBackground(shape(CARD,20));
        TextView heroTitle=label("Your watch, your style",19,TEXT);heroTitle.setTypeface(null,Typeface.BOLD);hero.addView(heroTitle);
        TextView desc=label("Browse the collection, save favorites, and send a face to your watch.",14,MUTED);
        desc.setPadding(0,dp(8),0,dp(14));hero.addView(desc);
        TextView launch=action("Open Galaxy Wearable");launch.setOnClickListener(v->openWearable());hero.addView(launch);root.addView(hero);
        EditText search=new EditText(this);search.setSingleLine(true);search.setTextColor(TEXT);search.setHintTextColor(MUTED);
        search.setHint("Search faces");search.setTextSize(16);search.setImeOptions(EditorInfo.IME_ACTION_DONE);
        search.setPadding(dp(16),0,dp(16),0);search.setBackground(shape(CARD,18));
        LinearLayout.LayoutParams searchParams=new LinearLayout.LayoutParams(-1,dp(52));searchParams.setMargins(0,dp(20),0,dp(12));root.addView(search,searchParams);
        search.addTextChangedListener(new TextWatcher(){public void beforeTextChanged(CharSequence s,int st,int c,int a){} public void onTextChanged(CharSequence s,int st,int before,int n){query=s.toString().trim().toLowerCase(Locale.ROOT);render();} public void afterTextChanged(Editable e){}});
        HorizontalScrollView horizontal=new HorizontalScrollView(this);horizontal.setHorizontalScrollBarEnabled(false);
        filters=new LinearLayout(this);horizontal.addView(filters);root.addView(horizontal);
        count=label("",14,MUTED);count.setPadding(0,dp(20),0,dp(5));root.addView(count);
        results=new LinearLayout(this);results.setOrientation(LinearLayout.VERTICAL);root.addView(results);
        scroll.addView(root);galleryView=scroll;setContentView(scroll);renderFilters();render();
    }
    private void renderFilters(){
        filters.removeAllViews();
        ArrayList<String> choices=new ArrayList<>();choices.add("All");choices.add("Favorites");
        for(String s:collections)choices.add(s);
        for(String choice:choices){
            TextView chip=label(choice,14,choice.equals(collection)?BG:TEXT);chip.setPadding(dp(14),dp(9),dp(14),dp(9));
            chip.setBackground(shape(choice.equals(collection)?MINT:CARD,22));chip.setContentDescription("Filter "+choice);
            LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(-2,-2);p.setMargins(0,0,dp(8),0);filters.addView(chip,p);
            chip.setOnClickListener(v->{collection=choice;renderFilters();render();});
        }
    }
    private void render(){
        if(results==null)return;
        results.removeAllViews();int shown=0;
        for(int i=0;i<names.size();i++){
            String name=names.get(i);int index=i;
            if(!name.toLowerCase(Locale.ROOT).contains(query))continue;
            if(collection.equals("Favorites")&&!favorite(name))continue;
            if(!collection.equals("All")&&!collection.equals("Favorites")&&!collection.equals(collections[i/3]))continue;
            shown++;
            LinearLayout card=new LinearLayout(this);card.setGravity(Gravity.CENTER_VERTICAL);card.setPadding(dp(12),dp(10),dp(12),dp(10));card.setBackground(shape(CARD,20));
            LinearLayout.LayoutParams cp=new LinearLayout.LayoutParams(-1,-2);cp.setMargins(0,dp(10),0,0);results.addView(card,cp);
            card.addView(preview(name,104));
            LinearLayout body=new LinearLayout(this);body.setOrientation(LinearLayout.VERTICAL);body.setPadding(dp(16),0,0,0);
            card.addView(body,new LinearLayout.LayoutParams(0,-2,1));
            TextView number=label(String.format(Locale.ROOT,"%02d  ·  %s",i+1,collections[i/3].toUpperCase(Locale.ROOT)),10,MINT);body.addView(number);
            TextView title=label(name,20,TEXT);title.setTypeface(null,Typeface.BOLD);title.setPadding(0,dp(5),0,dp(5));body.addView(title);
            body.addView(label("View details  →",13,MUTED));
            TextView star=label(favorite(name)?"★":"☆",28,favorite(name)?MINT:MUTED);star.setPadding(dp(8),dp(12),dp(8),dp(12));star.setContentDescription((favorite(name)?"Remove ":"Add ")+name+" favorite");card.addView(star);
            star.setOnClickListener(v->{getPreferences(MODE_PRIVATE).edit().putBoolean("favorite_"+name,!favorite(name)).apply();render();});
            card.setOnClickListener(v->showFace(name,index));
        }
        count.setText(shown+" "+(shown==1?"face":"faces"));
        if(shown==0){TextView empty=label("No faces found. Try another search or filter.",15,MUTED);empty.setPadding(0,dp(20),0,0);results.addView(empty);}
    }
    private void closeDetail() {
        detailOpen=false;
        setContentView(galleryView);
        render();
    }
    @SuppressLint("GestureBackNavigation")
    @Override public void onBackPressed() {
        if (detailOpen) closeDetail(); else super.onBackPressed();
    }

    private void showFace(String name,int index){
        detailOpen=true;
        final String[] suffix={""};
        ScrollView page=new ScrollView(this);page.setFillViewport(true);page.setBackgroundColor(BG);
        LinearLayout body=new LinearLayout(this);body.setOrientation(LinearLayout.VERTICAL);body.setPadding(dp(20),dp(20),dp(20),dp(32));
        TextView back=label("←  Collection",16,MINT);back.setPadding(0,dp(5),0,dp(18));back.setOnClickListener(v->onBackPressed());body.addView(back);
        TextView number=label(String.format(Locale.ROOT,"%02d  ·  %s",index+1,collections[index/3].toUpperCase(Locale.ROOT)),11,MINT);
        number.setLetterSpacing(.08f);body.addView(number);
        TextView title=label(name,34,TEXT);title.setTypeface(null,Typeface.BOLD);title.setPadding(0,dp(4),0,dp(16));body.addView(title);
        ImageView hero=preview(name,260);
        LinearLayout frame=new LinearLayout(this);frame.setGravity(Gravity.CENTER);frame.setPadding(0,dp(8),0,dp(8));frame.addView(hero);body.addView(frame);
        TextView note=label("Illustrative preview · time and data are examples",12,MUTED);note.setGravity(Gravity.CENTER);body.addView(note);
        TextView appearance=label("Appearance",21,TEXT);appearance.setTypeface(null,Typeface.BOLD);appearance.setPadding(0,dp(25),0,dp(5));body.addView(appearance);
        TextView description=label("Choose a color and font combination to send to your watch.",14,MUTED);description.setPadding(0,0,0,dp(12));body.addView(description);
        LinearLayout choices=new LinearLayout(this);choices.setOrientation(LinearLayout.VERTICAL);body.addView(choices);
        String[] labels={"Original","Gold · Bold","Ice · Compact"};
        String[] values={"","_gold","_ice"};
        TextView[] rows=new TextView[3];
        for(int i=0;i<3;i++){
            final int choice=i;
            rows[i]=label(labels[i],16,TEXT);rows[i].setPadding(dp(16),dp(14),dp(16),dp(14));rows[i].setBackground(shape(CARD,16));rows[i].setClickable(true);
            LinearLayout.LayoutParams row=new LinearLayout.LayoutParams(-1,-2);row.setMargins(0,0,0,dp(8));choices.addView(rows[i],row);
            rows[i].setOnClickListener(v->{
                suffix[0]=values[choice];
                try { hero.setImageDrawable(Drawable.createFromStream(getAssets().open("looks/"+name.toLowerCase(Locale.ROOT)+suffix[0]+".png"),null)); } catch(Exception ignored){}
                for(int j=0;j<rows.length;j++){rows[j].setText((j==choice?"✓   ":"      ")+labels[j]);rows[j].setTextColor(j==choice?MINT:TEXT);}
            });
        }
        rows[0].performClick();
        TextView complications=label("Complications",21,TEXT);complications.setTypeface(null,Typeface.BOLD);complications.setPadding(0,dp(16),0,dp(8));body.addView(complications);
        TextView compGuide=label("Choose providers for the date, battery and other slots in the watch editor after installation.",14,MUTED);body.addView(compGuide);
        TextView wearable=label("Open Galaxy Wearable  →",15,MINT);wearable.setPadding(0,dp(12),0,dp(18));wearable.setOnClickListener(v->openWearable());body.addView(wearable);
        TextView send=action("Send to watch");send.setOnClickListener(v->sendFace(name+suffix[0]));body.addView(send);
        TextView help=label("If the sent face is not visible, activate it from the Quiet Faces companion on the watch.",13,MUTED);help.setPadding(0,dp(12),0,0);body.addView(help);
        page.addView(body);setContentView(page);
    }
}
