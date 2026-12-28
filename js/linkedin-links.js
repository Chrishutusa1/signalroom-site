// LinkedIn profile links for Signal Room Podcast guests
(function() {
    var linkedInUrls = {
        'Blaine Mathieu': 'https://www.linkedin.com/in/bmathieu/',
        'Paula Reece': 'https://www.linkedin.com/in/paulasreece',
        'Dr. Gleb Tsipursky': 'https://www.linkedin.com/in/dr-gleb-tsipursky/',
        'Dr. Laura Purdy': 'https://www.linkedin.com/in/laura-purdy-md',
        'Boris Berenberg': 'https://www.linkedin.com/in/borisberenberg',
        'Jay Sunchu': 'https://www.linkedin.com/in/jsunchu/',
        'Tristen Brady': 'https://www.linkedin.com/in/tristen-brady-11846b158/',
        'Dr. Harvey Castro': 'https://www.linkedin.com/in/harveycastromd',
        'Andy Moye': 'https://www.linkedin.com/in/andymoye',
        'Dr. Latha Karthigaa': 'https://www.linkedin.com/in/lathakarthigaa/',
        'Darcy Sullivan': 'https://www.linkedin.com/in/darcymsullivan',
        'Kaled Alhanafi': 'https://www.linkedin.com/in/kaled',
        'Vasanth Mudavatu': 'https://www.linkedin.com/in/vasanth-mudavatu-4580776',
        'Darcy Sullivan': 'https://www.linkedin.com/in/darcymsullivan',
        'Aaron Bach': 'https://www.linkedin.com/in/aaronbach',
        'David Niewolny': 'https://www.linkedin.com/in/davidniewolny',
        'Gretchen Heinen': 'https://www.linkedin.com/in/gretchenheinen',
        'Michael Johns': 'https://www.linkedin.com/in/michaeljohns3',
        'Dr. Declan Kelly': 'https://www.linkedin.com/in/declan-kelly-484bb7187',
        'Declan Kelly': 'https://www.linkedin.com/in/declan-kelly-484bb7187',
        'Tomer & Erez Lankri': [['Tomer Lankri', 'https://www.linkedin.com/in/tomer-lankri'], ['Erez Lankri', 'https://www.linkedin.com/in/lankrierez']],
        'Lisa Marceau': 'https://www.linkedin.com/in/lisamarceau',
        'Dr. Angela C. Meyers': 'https://www.linkedin.com/in/drangelacmeyers',
        'Dr. Bharat Tewarie': 'https://www.linkedin.com/in/bharattewarie',
        'Dr. AJ Blood': 'https://www.linkedin.com/in/alexander-blood-md-msc-facc-abom-a8654a23',
        'Dr. Sarah Matt': 'https://www.linkedin.com/in/sarahmattmd',
        'Arnaud Saint-Paul': 'https://www.linkedin.com/in/arnaudsaintpaul',
        'Travis Garland': 'https://www.linkedin.com/in/travis-garland',
        'David Sichel': 'https://www.linkedin.com/in/david-sichel-blueshirtmedia',
        'Angel Mena': 'https://www.linkedin.com/in/angeljmenamd',
        'Ratnadeep Bhattacharjee': 'https://www.linkedin.com/in/ratnadeepbhattacharjee',
        'Susie Branagan': 'https://www.linkedin.com/in/susie-branagan-bsn-rn-b6319339',
        'Gary Cao': 'https://www.linkedin.com/in/garycao',
        'Aleida Lanza': 'https://www.linkedin.com/in/aleidalanza',
        'Brian Sutherland': 'https://www.linkedin.com/in/briandsutherland',
        'Mark Gendreau': 'https://www.linkedin.com/in/markgendreaumd',
        'Amanda Roser': 'https://www.linkedin.com/in/amandabroser',
        'MarKeisha Snaith': 'https://www.linkedin.com/in/markeishasnaith',
        'Natasha Dole': 'https://www.linkedin.com/in/natashadole',
        'David Finkelshteyn': 'https://www.linkedin.com/in/david-finkelshteyn-03191a130',
        'Danette McGilvray': 'https://www.linkedin.com/in/danette-mcgilvray',
        'Guman Chauhan': 'https://www.linkedin.com/in/guman-chauhan-m-s-cissp-cism-600824103',
        'Amit Shivpuja': 'https://www.linkedin.com/in/amitshivpuja',
        'Anitha Mareedu': 'https://www.linkedin.com/in/anithamareedu',
        'Asha Mahesh': 'https://www.linkedin.com/in/asha-mahesh',
        'Barry Chaiken': 'https://www.linkedin.com/in/barrychaiken',
        'Carol Velandia': 'https://www.linkedin.com/in/carol-velandia-mba-chi-pmp-msw-599b753',
        'Keshavan Seshadri': 'https://www.linkedin.com/in/keshavan-seshadri',
        'Larry Kuhn': 'https://www.linkedin.com/in/larrykuhn',
        'Parth Gargish': 'https://www.linkedin.com/in/parthgargish',
        'Ritu Chakrawarty': 'https://www.linkedin.com/in/ritu-chakrawarty',
        'Carly Caminiti': 'https://www.linkedin.com/in/carlycaminiti',
        'Andre Samokish': 'https://www.linkedin.com/in/andresamokish',
        'Lorraine Fernandes': 'https://www.linkedin.com/in/lorraine-fernandes-07723b1',
        'Poonam Patel': 'https://www.linkedin.com/in/poonam-patel-430134b4',
        'Sid Dutta': 'https://www.linkedin.com/in/sid-dutta',
        'Steven Labkoff': 'https://www.linkedin.com/in/stevelabkoff',
        'Diane Weaver': 'https://www.linkedin.com/in/diane-weaver-67379b8',
        'Katherine Tuominen': 'https://www.linkedin.com/in/katherine-tuominen',
        'Angela Millan': 'https://www.linkedin.com/in/angela-millan-np',
        'Bennett Borden': 'https://www.linkedin.com/in/bennett-borden',
        '\u00D6mer Atl\u0131': 'https://www.linkedin.com/in/dromeratli', // key renders as 'Omer Atli' with O-umlaut + dotless i (matches the guest-card name)
        'Aaron Puckett': 'https://www.linkedin.com/in/aaronwpuckett',
        'Pranava Adduri': 'https://www.linkedin.com/in/padduri'
    };

    var linkedInSvg = '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="currentColor"><path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/></svg>';

    function lookupName(raw) {
        var name = (raw || '').trim();
        return linkedInUrls[name] || linkedInUrls[name.replace(/^Dr\.\s+/, '')];
    }

    // Handle guest cards on guests.html
    document.querySelectorAll('.guest-card').forEach(function(card) {
        var nameEl = card.querySelector('.guest-card-name');
        if (!nameEl) return;
        var name = nameEl.textContent.trim();
        var url = lookupName(name);
        if (!url) return;
        // A joint card maps to a list of [person, url] pairs: one icon per person
        var people = Array.isArray(url) ? url : [[name, url]];

        var wrapper = document.createElement('div');
        wrapper.className = 'guest-card-wrapper';
        card.parentNode.insertBefore(wrapper, card);
        wrapper.appendChild(card);

        people.forEach(function(person, i) {
            var link = document.createElement('a');
            link.href = person[1];
            link.className = 'guest-linkedin';
            link.target = '_blank';
            link.rel = 'noopener';
            link.title = 'View ' + person[0] + ' on LinkedIn';
            link.setAttribute('aria-label', 'View ' + person[0] + ' on LinkedIn');
            link.innerHTML = linkedInSvg;
            if (i > 0) link.style.right = (10 + 34 * i) + 'px';
            link.addEventListener('click', function(e) { e.stopPropagation(); });
            wrapper.appendChild(link);
        });
    });

    // Handle sidebar guest on episode pages
    document.querySelectorAll('.sidebar-guest').forEach(function(sidebar) {
        var nameEl = sidebar.querySelector('h3');
        if (!nameEl) return;
        var name = nameEl.textContent.trim();
        var url = lookupName(name);
        if (!url || Array.isArray(url)) return;

        var link = document.createElement('a');
        link.href = url;
        link.className = 'sidebar-guest-linkedin';
        link.target = '_blank';
        link.rel = 'noopener';
        link.title = 'View ' + name + ' on LinkedIn';
        link.innerHTML = linkedInSvg + ' LinkedIn Profile';
        sidebar.appendChild(link);
    });
})();
