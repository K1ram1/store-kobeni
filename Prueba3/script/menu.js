const btn_anterior = document.getElementById("btn-anterior");
const btn_siguiente = document.getElementById("btn-siguiente");
const carrusel_pista = document.querySelector(".carrusel");
const carrusel_img = document.getElementsByClassName("carrusel-img");


let indice=0;

function mostrarimagen(){
    carrusel_pista.style.transform = `translateX(-${indice * 100}%)`
}

btn_anterior.addEventListener("click", function(){
    indice--;
    if (indice < 0){
        indice = carrusel_img.length - 1;
    }
    mostrarimagen();
})
btn_siguiente.addEventListener("click", function(){
    indice++;
    if (indice >= carrusel_img.length){
        indice = 0;
    }
    mostrarimagen();
})