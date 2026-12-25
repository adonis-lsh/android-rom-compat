.class public Llab/x10/later/Boot;
.super Landroid/content/BroadcastReceiver;

.method public constructor <init>()V
    .locals 0
    invoke-direct {p0}, Landroid/content/BroadcastReceiver;-><init>()V
    return-void
.end method

.method public onReceive(Landroid/content/Context;Landroid/content/Intent;)V
    .locals 6
    new-instance v0, Landroid/content/Intent;
    invoke-direct {v0}, Landroid/content/Intent;-><init>()V
    const-string v1, "com.xiaomi.mico.settings"
    const-string v2, "com.xiaomi.mico.settings.bigscreen.BigSettingActivity"
    invoke-virtual {v0,v1,v2}, Landroid/content/Intent;->setClassName(Ljava/lang/String;Ljava/lang/String;)Landroid/content/Intent;
    const v1, 0x10000000
    invoke-virtual {v0,v1}, Landroid/content/Intent;->addFlags(I)Landroid/content/Intent;
    const/4 v2, 0
    const v3, 0x44000000
    invoke-static {p1,v2,v0,v3}, Landroid/app/PendingIntent;->getActivity(Landroid/content/Context;ILandroid/content/Intent;I)Landroid/app/PendingIntent;
    move-result-object v5
    invoke-static {}, Landroid/os/SystemClock;->elapsedRealtime()J
    move-result-wide v3
    const-wide/32 v0, 210000
    add-long/2addr v3, v0
    const-string v0, "alarm"
    invoke-virtual {p1,v0}, Landroid/content/Context;->getSystemService(Ljava/lang/String;)Ljava/lang/Object;
    move-result-object v1
    check-cast v1, Landroid/app/AlarmManager;
    const/4 v2, 3
    invoke-virtual {v1,v2,v3,v4,v5}, Landroid/app/AlarmManager;->setExact(IJLandroid/app/PendingIntent;)V
    const-string v1, "alarm-scheduled"
    const/4 v2, 0
    invoke-virtual {p1,v1,v2}, Landroid/content/Context;->openFileOutput(Ljava/lang/String;I)Ljava/io/FileOutputStream;
    move-result-object v0
    invoke-virtual {v0}, Ljava/io/FileOutputStream;->close()V
    return-void
.end method
