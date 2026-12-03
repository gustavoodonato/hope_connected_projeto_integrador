const API_URL = "http://127.0.0.1:5000";
const CHAVE_SESSAO = "hc_sessao";

const Sessao = {
    salvar(token, usuario) {
        localStorage.setItem(CHAVE_SESSAO, JSON.stringify({ token, usuario }));
    },
    ler() {
        try {
            return JSON.parse(localStorage.getItem(CHAVE_SESSAO));
        } catch (e) {
            return null;
        }
    },
    token() {
        const sessao = this.ler();
        return sessao ? sessao.token : null;
    },
    usuario() {
        const sessao = this.ler();
        return sessao ? sessao.usuario : null;
    },
    limpar() {
        localStorage.removeItem(CHAVE_SESSAO);
    },
};

async function requisitar(caminho, { metodo = "GET", dados = null, autenticada = false } = {}) {
    const headers = {};
    if (dados !== null) headers["Content-Type"] = "application/json";
    if (autenticada) {
        const token = Sessao.token();
        if (token) headers["Authorization"] = `Bearer ${token}`;
    }

    let resposta;
    try {
        resposta = await fetch(`${API_URL}${caminho}`, {
            method: metodo,
            headers,
            body: dados !== null ? JSON.stringify(dados) : undefined,
        });
    } catch (e) {
        return { ok: false, status: 0, corpo: null };
    }

    let corpo = null;
    try {
        corpo = await resposta.json();
    } catch (e) {
        
    }

    if (resposta.status === 401 && autenticada) {
        Sessao.limpar();
        document.dispatchEvent(new CustomEvent("hc:sessao-expirada"));
    }

    return { ok: resposta.ok, status: resposta.status, corpo };
}

// ---------- rotas de user ----------
const entrar = (email, senha) =>
    requisitar("/login", { metodo: "POST", dados: { email, senha } });

const criarUsuario = (dados) =>
    requisitar("/users", { metodo: "POST", dados });

const buscarUsuario = (id) =>
    requisitar(`/users/${id}`, { autenticada: true });

const listarEmpresas = () =>
    requisitar("/users", { autenticada: true });

const atualizarUsuario = (id, dados) =>
    requisitar(`/users/${id}`, { metodo: "PATCH", dados, autenticada: true });

const excluirUsuario = (id) =>
    requisitar(`/users/${id}`, { metodo: "DELETE", autenticada: true });

// ---------- rotas de impressoras ----------
const listarImpressoras = (fornecedorId) =>
    requisitar(`/impressoras?fornecedor_id=${fornecedorId}`, { autenticada: true });

const listarMinhasImpressoras = () =>
    requisitar("/impressoras", { autenticada: true });

const criarImpressora = (dados) =>
    requisitar("/impressoras", { metodo: "POST", dados, autenticada: true });

const atualizarImpressora = (id, dados) =>
    requisitar(`/impressoras/${id}`, { metodo: "PATCH", dados, autenticada: true });

const excluirImpressora = (id) =>
    requisitar(`/impressoras/${id}`, { metodo: "DELETE", autenticada: true });

// ---------- mensagens para a pessoa ----------
const mensagens = {
    0: "Não foi possível conectar ao servidor.",
    400: "Confira os dados preenchidos.",
    401: "Sua sessão expirou. Entre novamente.",
    403: "Você não tem permissão para isso.",
    404: "Não encontrado.",
    409: "Este e-mail já está cadastrado.",
    500: "Erro no servidor. Tente novamente.",
};

function mensagemDeErro(resultado) {
    return mensagens[resultado.status] || "Não foi possível completar a ação.";
}