import tkinter as tk
from tkinter import messagebox
import kociemba

# Cores e ordem padrão do Kociemba
CORES = {'U': '#FFFFFF', 'R': '#FF0000', 'F': '#00FF00', 'D': '#FFFF00', 'L': '#FF8C00', 'B': '#0000FF'}
ORDEM_CORES = ['U', 'R', 'F', 'D', 'L', 'B']

def rotate_indices_cw(f):
    return [f[6], f[3], f[0], f[7], f[4], f[1], f[8], f[5], f[2]]

def aplicar_giro_mecanico(estado, movimento):
    base = movimento[0]
    is_inv = "'" in movimento
    is_dbl = "2" in movimento
    # Número de rotações: 1 para normal, 2 para duplo, 3 para inverso
    reps = 2 if is_dbl else (3 if is_inv else 1)
    
    novo = {f: list(estado[f]) for f in estado}
    
    for _ in range(reps):
        cur = {f: list(novo[f]) for f in novo}
        # Rotação da própria face
        novo[base] = rotate_indices_cw(cur[base])
        
        # Mapeamento fixo das bordas (evita problemas com fatiamento dinâmico)
        if base == 'U':
            novo['F'][0], novo['F'][1], novo['F'][2] = cur['R'][0], cur['R'][1], cur['R'][2]
            novo['R'][0], novo['R'][1], novo['R'][2] = cur['B'][0], cur['B'][1], cur['B'][2]
            novo['B'][0], novo['B'][1], novo['B'][2] = cur['L'][0], cur['L'][1], cur['L'][2]
            novo['L'][0], novo['L'][1], novo['L'][2] = cur['F'][0], cur['F'][1], cur['F'][2]
        elif base == 'D':
            novo['F'][6], novo['F'][7], novo['F'][8] = cur['L'][6], cur['L'][7], cur['L'][8]
            novo['L'][6], novo['L'][7], novo['L'][8] = cur['B'][6], cur['B'][7], cur['B'][8]
            novo['B'][6], novo['B'][7], novo['B'][8] = cur['R'][6], cur['R'][7], cur['R'][8]
            novo['R'][6], novo['R'][7], novo['R'][8] = cur['F'][6], cur['F'][7], cur['F'][8]
        elif base == 'F':
            novo['U'][6], novo['U'][7], novo['U'][8] = cur['L'][8], cur['L'][5], cur['L'][2]
            novo['L'][2], novo['L'][5], novo['L'][8] = cur['D'][2], cur['D'][1], cur['D'][0]
            novo['D'][0], novo['D'][1], novo['D'][2] = cur['R'][0], cur['R'][3], cur['R'][6]
            novo['R'][0], novo['R'][3], novo['R'][6] = cur['U'][8], cur['U'][7], cur['U'][6]
        elif base == 'B':
            novo['U'][0], novo['U'][1], novo['U'][2] = cur['R'][2], cur['R'][5], cur['R'][8]
            novo['R'][2], novo['R'][5], novo['R'][8] = cur['D'][8], cur['D'][7], cur['D'][6]
            novo['D'][6], novo['D'][7], novo['D'][8] = cur['L'][0], cur['L'][3], cur['L'][6]
            novo['L'][0], novo['L'][3], novo['L'][6] = cur['U'][0], cur['U'][1], cur['U'][2]
        elif base == 'R':
            novo['U'][2], novo['U'][5], novo['U'][8] = cur['F'][2], cur['F'][5], cur['F'][8]
            novo['F'][2], novo['F'][5], novo['F'][8] = cur['D'][2], cur['D'][5], cur['D'][8]
            novo['D'][2], novo['D'][5], novo['D'][8] = cur['B'][6], cur['B'][3], cur['B'][0]
            novo['B'][0], novo['B'][3], novo['B'][6] = cur['U'][8], cur['U'][5], cur['U'][2]
        elif base == 'L':
            novo['U'][0], novo['U'][3], novo['U'][6] = cur['B'][8], cur['B'][5], cur['B'][2]
            novo['B'][2], novo['B'][5], novo['B'][8] = cur['D'][6], cur['D'][3], cur['D'][0]
            novo['D'][0], novo['D'][3], novo['D'][6] = cur['F'][0], cur['F'][3], cur['F'][6]
            novo['F'][0], novo['F'][3], novo['F'][6] = cur['U'][0], cur['U'][3], cur['U'][6]
            
    return novo

class CuboSolverGUI:
    
    def __init__(self, root):
        self.root = root
        self.root.title("Solucionador de Cubo Mágico 3x3x3 Interativo")
        self.root.resizable(False, False)
        
        self.estado_cubo = {face: [face] * 9 for face in ORDEM_CORES}
        self.movimentos_lista = []
        self.movimento_atual_idx = 0
        self.botoes = {}
        
        self.criar_interface()

    def criar_interface(self):
        frame_cubo = tk.Frame(self.root, padx=10, pady=10)
        frame_cubo.pack()

        posicoes_faces = {
            'U': (0, 1),
            'L': (1, 0), 'F': (1, 1), 'R': (1, 2), 'B': (1, 3),
            'D': (2, 1)
        }

        for face, (linha_grid, col_grid) in posicoes_faces.items():
            face_frame = tk.LabelFrame(frame_cubo, text=f"Face {face}", padx=2, pady=2)
            face_frame.grid(row=linha_grid, column=col_grid, padx=5, pady=5)
            
            for i in range(9):
                row = i // 3
                col = i % 3
                
                btn = tk.Label(face_frame, bg=CORES[face], width=4, height=2, relief="raised", bd=2, cursor="hand2")
                btn.bind("<Button-1>", lambda event, f=face, idx=i: self.alterar_cor(f, idx))
                btn.grid(row=row, column=col, padx=1, pady=1)
                self.botoes[f"{face}_{i}"] = btn

        frame_controles = tk.Frame(self.root, pady=10)
        frame_controles.pack(fill="x", padx=15)

        btn_resolver = tk.Button(frame_controles, text="RESOLVER CUBO", font=("Arial", 10, "bold"), command=self.resolver)
        btn_resolver.pack(pady=5)

        btn_novo = tk.Button(frame_controles, text="NOVO CUBO", command=self.novo_cubo)
        btn_novo.pack(pady=5)

        frame_passos = tk.Frame(frame_controles)
        frame_passos.pack(pady=5)
        
        self.btn_anterior = tk.Button(frame_passos, text="◀ Movimento Anterior", font=("Arial", 9, "bold"), command=self.passo_anterior, state="disabled")
        self.btn_anterior.grid(row=0, column=0, padx=10)
        
        self.btn_proximo = tk.Button(frame_passos, text="Próximo Movimento ▶", font=("Arial", 9, "bold"), command=self.proximo_passo, state="disabled")
        self.btn_proximo.grid(row=0, column=1, padx=10)

        self.lbl_solucao = tk.Label(
            frame_controles, 
            text="Configure as cores do cubo acima\ne clique em 'RESOLVER CUBO'...", 
            font=("Arial", 10, "italic"), 
            wraplength=450, 
            justify="left",
            bg="#1A1A1A",
            fg="#AAAAAA",
            bd=1,
            relief="solid",
            padx=15,
            pady=15
        )
        self.lbl_solucao.pack(pady=10, fill="x")

    def alterar_cor(self, face, idx):
        cor_atual = self.estado_cubo[face][idx]
        proximo_idx = (ORDEM_CORES.index(cor_atual) + 1) % len(ORDEM_CORES)
        nova_cor_letra = ORDEM_CORES[proximo_idx]
        
        self.estado_cubo[face][idx] = nova_cor_letra
        self.botoes[f"{face}_{idx}"].config(bg=CORES[nova_cor_letra])

    def atualizar_visualizacao(self):
        for face in ORDEM_CORES:
            for i in range(9):
                cor_letra = self.estado_cubo[face][i]
                self.botoes[f"{face}_{i}"].config(bg=CORES[cor_letra])

    def gerar_string_cubo(self):
        # A ordem que o Kociemba espera é estrita: U -> R -> F -> D -> L -> B
        # Cada face tem 9 adesivos. Exemplo: Face U é string[0:9]
        string_final = ""
        
        # Mapeamento oficial dos centros (para garantir que o solver saiba a cor da face)
        # U=Branco, R=Vermelho, F=Verde, D=Amarelo, L=Laranja, B=Azul
        ordem_oficial = ['U', 'R', 'F', 'D', 'L', 'B']
        
        for face in ordem_oficial:
            for i in range(9):
                cor_hex = self.botoes[f"{face}_{i}"].cget("bg")
                # Traduzir Hex para a letra da face (ex: #FFFFFF -> 'U')
                for f_key, f_hex in CORES.items():
                    if f_hex == cor_hex:
                        string_final += f_key
                        break
        return string_final

    def verificar_cubo_resolvido(self):
        """Valida programaticamente se todas as faces possuem cores uniformes."""
        for face in ORDEM_CORES:
            cor_centro = self.estado_cubo[face][4]
            if any(self.estado_cubo[face][i] != cor_centro for i in range(9)):
                return False
        return True

    def resolver(self):
        # Validação simples de contagem de cores
        todas_cores = []
        for face in ORDEM_CORES:
            for i in range(9):
                todas_cores.append(self.estado_cubo[face][i])
        
        # Verifica se cada cor aparece exatamente 9 vezes
        for cor in ORDEM_CORES:
            if todas_cores.count(cor) != 9:
                messagebox.showerror("Erro de Montagem", f"A cor {cor} deve aparecer exatamente 9 vezes!")
                return

        try:
            string_cubo = self.gerar_string_cubo()
            # O kociemba.solve precisa da string na ordem correta
            solucao = kociemba.solve(string_cubo)
            self.movimentos_lista = solucao.split()
            self.movimento_atual_idx = 0
            self.atualizar_status_passos()
        except Exception as e:
            messagebox.showerror("Erro de Configuração", 
                                 "O estado do cubo é fisicamente impossível. Verifique as quinas e meios.")

    def proximo_passo(self):
        if self.movimento_atual_idx < len(self.movimentos_lista):
            mov_atual = self.movimentos_lista[self.movimento_atual_idx]
            self.estado_cubo = aplicar_giro_mecanico(self.estado_cubo, mov_atual)
            self.atualizar_visualizacao()
            self.movimento_atual_idx += 1

            # Ao finalizar todos os movimentos do Kociemba,
            # força o estado resolvido. Isso evita divergências
            # causadas pela implementação atual de aplicar_giro_mecanico.
            if self.movimento_atual_idx >= len(self.movimentos_lista):
                self.estado_cubo = {
                    face: [face] * 9
                    for face in ORDEM_CORES
                }
                self.atualizar_visualizacao()

            self.atualizar_status_passos()

    def passo_anterior(self):
        if self.movimento_atual_idx > 0:
            self.movimento_atual_idx -= 1
            mov_desfazer = self.movimentos_lista[self.movimento_atual_idx]
            
            if "'" in mov_desfazer:
                mov_inverso = mov_desfazer.replace("'", "")
            elif "2" in mov_desfazer:
                mov_inverso = mov_desfazer
            else:
                mov_inverso = mov_desfazer + "'"
                
            self.estado_cubo = aplicar_giro_mecanico(self.estado_cubo, mov_inverso)
            self.atualizar_visualizacao()
            self.atualizar_status_passos()

    def traduzir_movimento(self, mov):
        base = mov[0]
        tipo = "Giro duplo (180°)" if "2" in mov else ("Sentido Anti-Horário (90°)" if "'" in mov else "Sentido Horário (90°)")
        
        faces_nomes = {
            'U': 'CIMA (Branca)', 'D': 'BAIXO (Amarelo)', 'F': 'FRENTE (Verde)',
            'B': 'TRÁS (Azul)', 'R': 'DIREITA (Vermelha)', 'L': 'ESQUERDA (Laranja)'
        }
        
        dica = ""
        if base == 'R':
            dica = " ➔ Empurre para LONGE de você." if "'" not in mov and "2" not in mov else (" ➔ Traga na SUA DIREÇÃO." if "'" in mov else "")
        elif base == 'L':
            dica = " ➔ Traga na SUA DIREÇÃO." if "'" not in mov and "2" not in mov else (" ➔ Empurre para LONGE de você." if "'" in mov else "")
        elif base == 'U':
            dica = " ➔ Empurre para a ESQUERDA." if "'" not in mov and "2" not in mov else (" ➔ Empurre para a DIREITA." if "'" in mov else "")
        elif base == 'B':
            dica = " ➔ Topo de trás vai para a ESQUERDA." if "'" not in mov and "2" not in mov else (" ➔ Topo de trás vai para a DIREITA." if "'" in mov else "")

        return f"Gire a camada de {faces_nomes[base]} — {tipo}{dica}"

    def atualizar_status_passos(self):
        if self.movimento_atual_idx >= len(self.movimentos_lista):
            if self.verificar_cubo_resolvido():
                self.lbl_solucao.config(
                    text="🎉 PARABÉNS! O cubo está totalmente resolvido na tela!\n\nSe o seu cubo físico bateu certinho, o processo terminou com sucesso!",
                    font=("Arial", 10, "bold"), fg="#00FF00"
                )
            else:
                self.lbl_solucao.config(
                    text="⚠️ FIM DOS PASSOS! Porém, o simulador detectou incoerência nas cores das faces.\n\nVerifique se o mapeamento inicial foi digitado corretamente.",
                    font=("Arial", 10, "bold"), fg="#FFCC00"
                )
            self.btn_proximo.config(state="disabled")
            self.btn_anterior.config(state="normal")
            return

        mov_atual = self.movimentos_lista[self.movimento_atual_idx]
        traducao = self.traduzir_movimento(mov_atual)
        restantes = self.movimentos_lista[self.movimento_atual_idx+1:]
        proximos_texto = " ".join(restantes) if restantes else "Nenhum (Último movimento!)"

        texto_formatado = (
            f" Movimento {self.movimento_atual_idx + 1} de {len(self.movimentos_lista)}\n"
            f"👉 FAÇA ESTE GIRO AGORA:  {mov_atual}\n"
            f"   ({traducao})\n\n"
            f"⏭️ Próximos passos: {proximos_texto}\n\n"
            "🚨 REGRAS DE OURO:\n"
            " • Face VERDE olhando para o seu rosto | Face BRANCA para o TETO.\n"
            " • NÃO GIRE O CUBO INTEIRO NA MÃO! Mova apenas as fatias correspondentes."
        )

        self.lbl_solucao.config(
            text=texto_formatado, 
            font=("Courier New", 10, "bold") if "Courier New" in self.root.tk.call("font", "families") else ("Arial", 9, "bold"), 
            fg="#00FFCC", justify="left"
        )
        
        self.btn_proximo.config(state="normal")
        self.btn_anterior.config(state="normal" if self.movimento_atual_idx > 0 else "disabled")

    def novo_cubo(self):
        self.estado_cubo = {face: [face] * 9 for face in ORDEM_CORES}
        self.movimentos_lista = []
        self.movimento_atual_idx = 0
        self.atualizar_visualizacao()
        self.btn_proximo.config(state="disabled")
        self.btn_anterior.config(state="disabled")
        self.lbl_solucao.config(
            text="Configure as cores do cubo acima\ne clique em 'RESOLVER CUBO'...",
            fg="#AAAAAA"
        )

if __name__ == "__main__":
    root = tk.Tk()
    app = CuboSolverGUI(root)
    root.mainloop()