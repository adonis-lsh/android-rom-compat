.class public Llab/x10/check/Boot;
.super Landroid/content/BroadcastReceiver;

.method public constructor <init>()V
    .locals 0
    invoke-direct {p0}, Landroid/content/BroadcastReceiver;-><init>()V
    return-void
.end method

.method public onReceive(Landroid/content/Context;Landroid/content/Intent;)V
    .locals 3
    const-string v1, "boot-received"
    const/4 v2, 0
    invoke-virtual {p1,v1,v2}, Landroid/content/Context;->openFileOutput(Ljava/lang/String;I)Ljava/io/FileOutputStream;
    move-result-object v0
    invoke-virtual {v0}, Ljava/io/FileOutputStream;->close()V
    new-instance v0, Landroid/content/Intent;
    invoke-direct {v0}, Landroid/content/Intent;-><init>()V
    const-string v1, "com.xiaomi.mico.romupdate"
    const-string v2, "com.xiaomi.mico.romupdate.CheckUpdateActivity"
    invoke-virtual {v0,v1,v2}, Landroid/content/Intent;->setClassName(Ljava/lang/String;Ljava/lang/String;)Landroid/content/Intent;
    const v1, 0x10000000
    invoke-virtual {v0,v1}, Landroid/content/Intent;->addFlags(I)Landroid/content/Intent;
    invoke-virtual {p1,v0}, Landroid/content/Context;->startActivity(Landroid/content/Intent;)V
    const-string v1, "startActivity-returned"
    const/4 v2, 0
    invoke-virtual {p1,v1,v2}, Landroid/content/Context;->openFileOutput(Ljava/lang/String;I)Ljava/io/FileOutputStream;
    move-result-object v0
    invoke-virtual {v0}, Ljava/io/FileOutputStream;->close()V
    return-void
.end method
