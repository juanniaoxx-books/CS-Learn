:::intro 
**原书** 第4, 5, 6章
:::
### 进程

```
正在运行的程序 ---抽象--> 进程(Process)
```

### 进程API

!!! note "更近一步"
    推荐阅读: Advanced Programming in the UNIX Environment(Unix环境高级编程)

    - chapter 7 进程环境(Process Enviroment)
    - chpater 8 进程控制(Process Control)
    - chapter 9 进程关系(Process Relationships)
    - chapter 10 信号(Signals)

    The Linux Programming Interface（Linux编程接口）

    - chapter 20-22 [信号](https://juanniaoxx.github.io/Linux-UNIX-/chapters/ch20/)
    - chapter24-chapter28 [进程创建、终止、监控、程序执行等](https://juanniaoxx.github.io/Linux-UNIX-/chapters/ch24/)
    - chpater 34 [进程组、会话与作业控制](https://juanniaoxx.github.io/Linux-UNIX-/chapters/ch34/)

### 受限直接运行(Limited Direct Execution)

从`open()` --> `trap` ---> `syscall`
