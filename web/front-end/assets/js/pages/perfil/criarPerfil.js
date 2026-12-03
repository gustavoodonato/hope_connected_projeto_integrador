// Depende do api.js (Sessao, buscarUsuario, atualizarUsuario, mensagemDeErro).
// Carregue este arquivo DEPOIS do api.js no HTML.

(() => {
    const $ = (id) => document.getElementById(id);
    const valor = (id) => ($(id) ? $(id).value.trim() : undefined);

    // Monta o payload no formato que o back-end aceita: nome, phone, endereco
    function montarDados({ incluirEndereco = false } = {}) {
        const dados = {};

        const nome = valor("conta-nome");
        if (nome) dados.nome = nome;

        const phone = valor("conta-telefone");
        if (phone) dados.phone = phone;

        if (incluirEndereco) {
            dados.endereco = {
                cep: valor("end-cep"),
                logradouro: valor("end-rua"),
                numero: valor("end-numero"),
                complemento: null,
                bairro: valor("end-bairro"),
                cidade: valor("end-cidade"),
                estado: valor("end-uf"),
            };
        }
        return dados;
    }

    // Compara o que foi enviado com o que o GET devolveu
    function persistiu(enviado, salvo) {
        return Object.entries(enviado).every(([chave, v]) => {
            if (chave === "endereco") {
                const e = salvo.endereco ?? {};
                return Object.entries(v).every(([k, val]) => val === null || e[k] === val);
            }
            return salvo[chave] === v;
        });
    }

    // Envia ao BD (PATCH /users/<id>) e confirma com GET /users/<id>
    async function enviarPerfil(dados) {
        const sessao = Sessao.usuario();
        if (!sessao) return { ok: false, mensagem: "Sessão não encontrada. Entre novamente." };
        if (!Object.keys(dados).length) return { ok: false, mensagem: "Nada para enviar." };

        const resp = await atualizarUsuario(sessao.id, dados);
        if (!resp.ok) {
            const corpo = resp.corpo;
            const texto = typeof corpo === "string" ? corpo : corpo && (corpo.message || corpo.error);
            return { ok: false, mensagem: texto || mensagemDeErro(resp) };
        }

        // Confirma que realmente gravou: lê de novo do back-end
        const conf = await buscarUsuario(sessao.id);
        const salvo = conf.ok ? (conf.corpo.user ?? conf.corpo) : null;
        const gravou = salvo ? persistiu(dados, salvo) : false;

        if (!gravou) {
            console.warn("O back-end respondeu 200, mas os dados NÃO persistiram.", { enviado: dados, salvo });
            return { ok: false, mensagem: "O servidor aceitou, mas os dados não foram gravados." };
        }

        // Mantém a sessão local em dia
        const atual = Sessao.ler();
        Sessao.salvar(atual.token, { ...atual.usuario, nome: salvo.nome, email: salvo.email });

        return { ok: true, usuario: salvo };
    }

    window.montarDados = montarDados;
    window.enviarPerfil = enviarPerfil;
})();