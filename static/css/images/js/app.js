const searchInput = document.getElementById("searchInput");

const emailCards = document.querySelectorAll(".email-card");

if (searchInput) {

    searchInput.addEventListener("input", function () {

        const searchText = this.value.toLowerCase();

        emailCards.forEach(function (email) {

            const content =
                email.dataset.search.toLowerCase();

            if (content.includes(searchText)) {

                email.style.display = "block";

            } else {

                email.style.display = "none";

            }

        });

    });

}