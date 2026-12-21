from foundry import Plan, generate
import subprocess

sample=Plan(title='Борооны аялал',mission='Усыг ууршуулж үүл үүсгээд талдаа бороо оруул.',resources=['Ус','Уур','Үүл','Бороо'],goal=2,
    actions=[dict(name=n,source=i,target=j,cost=c,gain=g) for n,i,j,c,g in [
    ('Ууршуулах',0,1,2,2),('Хөргөх',1,2,1,1),('Бороо оруулах',2,3,2,1),('Хайлуулах',2,0,1,1)]])

if __name__=='__main__':
    try:
        print(generate('Усны эргэлт',lambda _:sample))
    except subprocess.CalledProcessError as e:
        print(e.stdout[-1800:],e.stderr[-1000:])
        raise
