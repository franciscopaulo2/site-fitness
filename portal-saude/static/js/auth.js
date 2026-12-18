const senha = document.getElementById('senha');
const caps = document.getElementById('caps');

// Botão de olho: alterna entre ocultar e exibir a senha
document.getElementById('olho').addEventListener('click', () => {
  senha.type = senha.type === 'password' ? 'text' : 'password';
});

// Caps Lock: verifica em qualquer tecla/clique da página, antes mesmo de digitar na senha
function verificaCaps(e) {
  if (e.getModifierState) caps.hidden = !e.getModifierState('CapsLock');
}
['keydown', 'keyup', 'mousedown'].forEach(ev => document.addEventListener(ev, verificaCaps));
