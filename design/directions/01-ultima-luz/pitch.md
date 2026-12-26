# Última luz

Um fim de tarde de verdade, no alto de uma montanha. Um inventor senta ali com a maçã na mão, o robozinho na frente e a bancada atrás, e a página não tem pressa: diz oi, conta que no momento você brinca com software e deixa a paisagem fazer o resto. Quem rola levanta o drone, vê a oficina ficar pequena, a noite chegar, e termina no espaço, onde cada trabalho é um planeta.

É o caminho mais cinematográfico dos dois: luz, madeira, latão e cobre que dão vontade de pegar na mão. As palavras são poucas e grandes. No menu, o drone para ao lado da opção escolhida e o farol dele acende o painel. Mandar uma mensagem fica sempre a um menu de distância.

## A ideia
A última luz do dia puxa a história inteira: do sol na montanha até o farol do drone, e do farol até os planetas acesos. A página usa só essa luz.

## Assinatura
O drone visto de cima. Ele é o ícone do botão Menu e, com o menu aberto, é o cursor: para ao lado da opção e ilumina o painel com o farol.

## Paleta
Um clima só, sem versão clara e escura: a própria cena vai do pôr do sol à noite.
- Noite `#0d0f20`: fundo e botão do menu
- Tinta `#25131f`: texto no céu claro e nos painéis
- Luz de lampião `#fdeed3`: texto na noite
- Superfície iluminada `#f4c582`, com campos em `#fbdfb0`: painéis
- Farol `#ffc766`: só o drone, o facho e o foco

## Fontes
- Títulos, opções e botões: Faculty Glyphic, uma letra de hastes abertas, como se cortada a formão
- Texto corrido e rótulos: Alegreya Sans, 500 e 700
- As duas são livres (OFL). Não há fonte monoespaçada: nada aqui pede uma.

## Como seria feita
Uma mistura, com a maior parte renderizada antes.
- **Montanha e subida:** o Studio parte das cenas 3D que geraram estes quadros e anima uma tomada contínua: ele levanta o drone, a câmera sobe, anoitece. Ela é renderizada em duas versões, uma para computador e uma para celular, e a rolagem avança e volta os quadros. É assim que a luz fica com esta qualidade num celular comum; em tempo real, ela perderia muito.
- **Espaço:** 3D em tempo real no navegador (Three.js), para os planetas girarem e responderem ao toque. Se o aparelho não der conta, entra a imagem parada, com os mesmos botões.
- **Página:** textos, menu, formulário e fichas são HTML de verdade por cima da cena, e não dependem dela para funcionar.
- **Antes de renderizar tudo:** o personagem precisa de um modelo melhor e de animação própria (mãos, tecido, rosto de perfil). É a parte mais trabalhosa.

Nesta prévia, a rolagem só troca uma imagem pela outra. A tomada contínua ainda não existe.

## Peso no celular
Estimativas, a confirmar com um teste em aparelho real:
- **Para abrir:** cerca de 0,3 a 0,5 MB (primeira imagem, fontes e página). O menu e o contato já funcionam aqui.
- **Depois, em segundo plano:** de 5 a 9 MB da subida, em partes, na ordem da rolagem.
- **Perto do espaço:** mais 1 a 2 MB dos planetas.
- **Fluidez:** meta de 60 quadros por segundo na página e no menu, e de 30 ou mais na cena, num celular intermediário.

As três imagens de celular desta prévia somam cerca de 0,5 MB (medido).

## Versão parada
Para quem pede menos movimento, usa economia de dados, tem um celular fraco ou está sem WebGL: os mesmos quadros, como imagens inteiras, um abaixo do outro, com os mesmos textos, planetas e menu. O menu troca de painel sem animação. Esta prévia já faz isso com a opção de reduzir movimento ligada; as outras condições ficam para a construção.

## O que é provisório
- **Textos:** todos são rascunho, menos "No momento, eu brinco com software.", que você aprovou.
- **Personagem:** é inventado e não tenta parecer com você. O modelo, a roupa e a pose ainda mudam.
- **Planetas:** a aparência de cada um é uma proposta. "Em breve" guarda lugar para um próximo trabalho.
- **"Ver o trabalho":** ainda não abre nada.
- **Redes:** "Rede 1" e "Rede 2" são lugares vazios. Quais aparecem é decisão sua.
- **Blog:** só o lugar está reservado.
- **Formulário:** é uma demonstração, não envia nada.
