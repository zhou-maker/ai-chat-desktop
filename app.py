import tkinter as tk, threading, json, urllib.request, os
CFG=os.path.join(os.path.expanduser("~"),".ai-chat-config.json")
def load():
    try: return json.load(open(CFG))
    except: return {"base":"https://api.deepseek.com/v1","model":"deepseek-chat","key":""}
def save(c): json.dump(c,open(CFG,"w"))
class App:
    def __init__(self,r):
        self.r=r; r.title("AI 聊天小工具"); r.geometry("760x560"); self.cfg=load(); self.hist=[]
        top=tk.Frame(r); top.pack(fill="x",padx=8,pady=6)
        for label,k,w in [("接口","base",34),("模型","model",20),("Key","key",24)]:
            tk.Label(top,text=label).pack(side="left"); e=tk.Entry(top,width=w,show="*" if k=="key" else ""); e.insert(0,self.cfg.get(k,"")); e.pack(side="left",padx=4); setattr(self,k,e)
        tk.Button(top,text="保存设置",command=self.save).pack(side="left")
        self.out=tk.Text(r,wrap="word"); self.out.pack(fill="both",expand=True,padx=8)
        bot=tk.Frame(r); bot.pack(fill="x",padx=8,pady=8)
        self.inp=tk.Entry(bot); self.inp.pack(side="left",fill="x",expand=True); self.inp.bind("<Return>",lambda e:self.send())
        tk.Button(bot,text="发送",command=self.send).pack(side="left",padx=6)
        self.log("系统","填好接口、模型和 Key，保存后就能聊。Key 只存在你自己电脑。")
    def save(self):
        self.cfg={k:getattr(self,k).get().strip() for k in("base","model","key")}; save(self.cfg); self.log("系统","设置已保存")
    def log(self,who,txt): self.out.insert("end",f"{who}：{txt}\n\n"); self.out.see("end")
    def send(self):
        q=self.inp.get().strip()
        if not q: return
        self.inp.delete(0,"end"); self.save(); self.log("我",q); self.hist.append({"role":"user","content":q})
        threading.Thread(target=self.call,daemon=True).start()
    def call(self):
        try:
            body=json.dumps({"model":self.cfg["model"],"messages":self.hist}).encode()
            req=urllib.request.Request(self.cfg["base"].rstrip("/")+"/chat/completions",data=body,headers={"Content-Type":"application/json","Authorization":"Bearer "+self.cfg["key"]})
            ans=json.load(urllib.request.urlopen(req,timeout=120))["choices"][0]["message"]["content"]
        except Exception as e: ans=f"出错了：{e}"
        self.hist.append({"role":"assistant","content":ans}); self.r.after(0,lambda:self.log("AI",ans))
if __name__=="__main__":
    root=tk.Tk(); App(root); root.mainloop()
