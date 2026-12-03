(() => {
    const $ = (id) => document.getElementById(id);

    // escreve o texto se o elemento existir; "-" quando o dado faltar
    function preencher(id, valor) {
        const el = $(id);
        if (el) el.textContent = valor ?? "-";
    }

    async function carregarPerfil() {
        const sessao = Sessao.usuario();
        if (!sessao) return;

        // busca os dados atualizados no back-end
        const resultado = await buscarUsuario(sessao.id);
        if (!resultado.ok) {
            console.error("Erro ao carregar perfil:", resultado.status, resultado.corpo);
            return;
        }

        const usuario = resultado.corpo.user ?? resultado.corpo;
        usuarioAtual = usuario;

        // parte comum (AJUSTE os ids aos do seu HTML)
        preencher("view-nome", usuario.nome);
        preencher("view-email", usuario.email);
        preencher("view-telefone", usuario.phone);

        // parte extra: só para empresas (quem não é da AACD)
        const ehEmpresa = String(usuario.role).toLowerCase() === "fornecedor";
        const painel = $("painel-endereco-empresa");
        if (painel) painel.classList.toggle("d-none", !ehEmpresa);

        if (ehEmpresa) {
            const e = usuario.endereco ?? {};
            preencher("view-rua", e.logradouro);
            preencher("view-numero", e.numero);
            preencher("view-bairro", e.bairro);
            preencher("view-cidade", e.cidade);
            preencher("view-uf", e.estado);
            preencher("view-cep", e.cep);
        }
    }

    let usuarioAtual = null;   // dados mais recentes do back-end

    function mensagemDoBackend(resultado) {
        const corpo = resultado.corpo;
        const texto = typeof corpo === "string" ? corpo : corpo && (corpo.message || corpo.error);
        return texto || mensagemDeErro(resultado);
    }

    // preenche os modais com os dados atuais ao abrir
    function preencherModais() {
        if (!usuarioAtual) return;
        const e = usuarioAtual.endereco ?? {};
        const set = (id, v) => { const el = $(id); if (el) el.value = v ?? ""; };

        set("conta-nome", usuarioAtual.nome);
        set("conta-email", usuarioAtual.email);
        set("conta-senha", "");
        set("conta-confirmar", "");

        set("end-cep", e.cep);
        set("end-rua", e.logradouro);
        set("end-numero", e.numero);
        set("end-bairro", e.bairro);
        set("end-cidade", e.cidade);
        set("end-uf", e.estado);
    }

    // envia o PATCH, atualiza a tela e fecha o modal
    async function enviar(form, modalId, dados) {
        const botao = form.querySelector("[type='submit']") || form.querySelector("button:not([type='button'])");
        const id = usuarioAtual?.id ?? Sessao.usuario()?.id;

        if (!id) {
            alert("Sessão não encontrada. Entre novamente.");
            return;
        }

        if (botao) botao.disabled = true;
        try {
            const resultado = await atualizarUsuario(id, dados);
            console.log("PATCH /users/" + id, dados, "→", resultado.status, resultado.corpo);

            if (!resultado.ok) {
                alert(mensagemDoBackend(resultado));
                return;
            }

            bootstrap.Modal.getOrCreateInstance($(modalId)).hide();
            await carregarPerfil();

            const sessao = Sessao.ler();
            if (sessao && usuarioAtual) {
                Sessao.salvar(sessao.token, { ...sessao.usuario, nome: usuarioAtual.nome, email: usuarioAtual.email });
            }
        } catch (erro) {
            console.error("Erro ao enviar:", erro);
            alert("Erro inesperado: " + erro.message);
        } finally {
            if (botao) botao.disabled = false;
        }
    }

    
    const formConta = $("form-atualizar-conta");
    if (formConta) {
        formConta.addEventListener("submit", (event) => {
            event.preventDefault();
            const nome = $("conta-nome").value.trim();
            if (!nome) return alert("Informe o nome.");

            enviar(formConta, "modal-atualizar-conta", { nome });
        });
    }

    
    const formEndereco = $("form-atualizar-endereco");
    if (formEndereco) {
        formEndereco.addEventListener("submit", (event) => {
            event.preventDefault();
            const v = (id) => $(id).value.trim();
            const endereco = {
                cep: v("end-cep"), logradouro: v("end-rua"), numero: v("end-numero"),
                complemento: usuarioAtual?.endereco?.complemento ?? null,
                bairro: v("end-bairro"), cidade: v("end-cidade"), estado: v("end-uf"),
            };
            if (Object.entries(endereco).some(([k, val]) => k !== "complemento" && !val)) {
                return alert("Preencha todos os campos do endereço.");
            }
            enviar(formEndereco, "modal-atualizar-endereco", { endereco });
        });
    }

    ["modal-atualizar-conta", "modal-atualizar-endereco"].forEach((id) => {
        const el = $(id);
        if (el) el.addEventListener("show.bs.modal", preencherModais);
    });

    window.carregarPerfil = carregarPerfil;
})();