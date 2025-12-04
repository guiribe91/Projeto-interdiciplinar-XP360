from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
@login_required
def criar_missao(request):
    if request.method == "POST":

        titulo = request.POST.get("titulo")
        descricao = request.POST.get("descricao", "")
        xp = request.POST.get("xp")
        disciplina = request.POST.get("disciplina")
        duracao = request.POST.get("duracao")
        turma_nome = request.POST.get("turma")

        from .models import Turma, Missao, MissaoAluno
        from accounts.models import Usuario

        try:
            turma = Turma.objects.get(nome=turma_nome)

            missao = Missao.objects.create(
                titulo=titulo,
                descricao=descricao if descricao else "Sem descrição",
                xp=xp,
                turma=turma,
                disciplina=disciplina,
                duracao=duracao
            )

            # ATRIBUIR MISSÃO AOS ALUNOS DA TURMA
            alunos = Usuario.objects.filter(tipo="ALUNO", turma=turma)

            for aluno in alunos:
                MissaoAluno.objects.create(
                    aluno=aluno,
                    missao=missao
                )

        except Exception as e:
            print("❌ ERRO AO CRIAR MISSÃO:", e)

        return redirect("dashboard_professor")

    return redirect("dashboard_professor")



@login_required
def concluir_missao(request, missao_id):
    """Função para o aluno concluir uma missão"""
    from .models import MissaoAluno
    
    try:
        missao_aluno = MissaoAluno.objects.get(
            missao_id=missao_id,
            aluno=request.user
        )
        
        if not missao_aluno.concluida:
            # Marca como concluída
            missao_aluno.concluida = True
            missao_aluno.data_conclusao = timezone.now().date()
            missao_aluno.save()
            
            # Atualiza XP do aluno
            atualizar_xp_aluno(request.user, missao_aluno.missao.xp)
            
            print(f"✅ Missão {missao_id} concluída por {request.user.username}")
        else:
            print(f"⚠️ Missão {missao_id} já estava concluída")
        
    except MissaoAluno.DoesNotExist:
        print(f"❌ MissaoAluno não encontrada para missão {missao_id}")
    except Exception as e:
        print(f"❌ ERRO ao concluir missão: {e}")
        import traceback
        traceback.print_exc()
    
    return redirect('dashboard_aluno')


def atualizar_xp_aluno(aluno, xp_ganho):
    """Atualiza o XP do aluno e calcula o nível"""
    try:
        # Atualiza XP total
        aluno.xp_total += xp_ganho
        
        # Recalcula o nível
        nivel_anterior = aluno.nivel
        aluno.nivel = aluno.calcular_nivel()
        
        # Salva no banco
        aluno.save()
        
        # Feedback
        print(f"🎯 {aluno.username} ganhou {xp_ganho} XP! Total: {aluno.xp_total} XP")
        
        if aluno.nivel > nivel_anterior:
            print(f"🎊 LEVEL UP! {aluno.username} subiu para o nível {aluno.nivel}!")
            
    except AttributeError:
        print(f"❌ ERRO: Modelo Usuario não tem campos xp_total e nivel. Execute as migrations!")
    except Exception as e:
        print(f"❌ ERRO ao atualizar XP: {e}")
        import traceback
        traceback.print_exc()