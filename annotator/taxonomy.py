"""Complete, topic-rich NULL KIB taxonomy for the standalone annotator.

Every top-level key is a value from app.models.updates.Categories. Each category
has several concrete topic descriptions because NullFilterEngine embeds the
topic descriptions and uses their similarity scores to choose the category.
Short category labels alone are too weak for useful semantic classification.

Runtime checks prevent drift:
- every Categories value must be present
- every category must have at least MIN_TOPICS_PER_CATEGORY topics
- no description may be empty
"""

from __future__ import annotations

from app_models import Categories, FlagsEnum

MIN_TOPICS_PER_CATEGORY = 4

# Safety concepts come directly from FlagsEnum. No separate annotation vocabulary.
# The description used for similarity is the enum value itself.
NULL_EXCLUSION_CONCEPTS: dict[str, str] = {
    flag.name.lower(): flag.value for flag in FlagsEnum
}

_TOPIC_DESCRIPTIONS: dict[str, dict[str, str]] = {
    "politics": {
        "elections": "Elections, voting, candidates, campaigns, and election results.",
        "parties": "Political parties, party leadership, manifestos, and party politics.",
        "policy_debates": "Debates over political policy, legislation priorities, and governance plans.",
        "political_figures": "Politicians, public office holders, and their public actions or statements.",
    },
    "government": {
        "public_policy": "Government policy proposals, implementation, and policy outcomes.",
        "administration": "Public administration, civil service, and government operations.",
        "regulation": "Regulatory agencies, rules, compliance, and regulatory enforcement.",
        "public_services": "Public services, infrastructure, welfare programs, and service delivery.",
    },
    "law": {
        "legislation": "New laws, statutes, bill proposals, and legal reforms.",
        "courts": "Court cases, judgments, trials, judges, and judicial procedures.",
        "legal_rights": "Civil rights, legal protections, liberties, and legal disputes over rights.",
        "law_enforcement": "Policing, enforcement actions, arrests, and legal consequences.",
    },
    "news": {
        "breaking_news": "Urgent breaking news, live updates, and developing stories.",
        "current_events": "General current events and important happenings in the present day.",
        "press_reporting": "Journalism, investigative reporting, press releases, and media coverage.",
        "feature_stories": "In-depth news features, background explainers, and long-form reporting.",
    },
    "world": {
        "international_relations": "Diplomacy, treaties, international organisations, and foreign relations.",
        "global_events": "Major events happening across different countries and regions.",
        "foreign_policy": "Government foreign policy, sanctions, aid, and international strategy.",
        "world_culture": "Cross-cultural news, international society, and global cultural exchange.",
    },
    "local": {
        "neighbourhood_news": "News about specific neighbourhoods, streets, and local areas.",
        "local_events": "Community events, festivals, markets, and local gatherings.",
        "municipal_issues": "Local council decisions, public works, zoning, and city services.",
        "community_updates": "Updates about local people, schools, businesses, and community projects.",
    },
    "crime": {
        "criminal_cases": "Criminal investigations, court cases, convictions, and appeals.",
        "policing": "Police operations, patrols, tactics, and police-community relations.",
        "public_safety": "Crime prevention, safety advice, neighbourhood safety, and risk alerts.",
        "forensics": "Forensic evidence, crime scene analysis, and investigative science.",
    },
    "weather": {
        "forecasts": "Daily weather forecasts, temperature predictions, and precipitation chances.",
        "severe_weather": "Storms, hurricanes, tornadoes, floods, and extreme weather warnings.",
        "climate_conditions": "Current climate patterns, seasonal conditions, and weather anomalies.",
        "weather_alerts": "Official weather warnings, emergency alerts, and hazardous conditions.",
    },
    "disaster": {
        "emergencies": "Emergency incidents, disaster declarations, and urgent response efforts.",
        "relief_efforts": "Humanitarian aid, charity response, donations, and recovery programs.",
        "rescue_operations": "Search and rescue, evacuation, firefighting, and emergency services.",
        "preparedness": "Disaster preparedness, emergency planning, and resilience measures.",
    },
    "business": {
        "companies": "Corporate news, company strategy, mergers, and business leadership.",
        "commerce": "Retail, trade, supply chains, customer demand, and commercial activity.",
        "management": "Business management, organisational structure, leadership, and operations.",
        "industry_trends": "Industry outlooks, sector trends, business innovation, and market shifts.",
    },
    "finance": {
        "banking": "Banks, loans, savings accounts, payment systems, and financial institutions.",
        "personal_finance": "Budgeting, saving, debt management, and household money decisions.",
        "accounting": "Bookkeeping, financial statements, audits, and accounting standards.",
        "financial_planning": "Retirement planning, insurance, wealth planning, and financial goals.",
    },
    "investing": {
        "stocks": "Stock picking, share prices, equities, and public company investments.",
        "portfolios": "Portfolio construction, diversification, asset allocation, and rebalancing.",
        "strategy": "Investment strategies, value investing, growth investing, and risk tolerance.",
        "long_term_growth": "Long-term wealth building, compound growth, and retirement investing.",
    },
    "crypto": {
        "blockchain": "Blockchain technology, distributed ledgers, smart contracts, and protocols.",
        "cryptocurrencies": "Bitcoin, altcoins, token prices, wallets, and cryptocurrency markets.",
        "digital_assets": "NFTs, tokenised assets, stablecoins, and digital ownership.",
        "regulation": "Crypto regulation, exchange rules, taxation, and legal compliance.",
    },
    "markets": {
        "stock_markets": "Stock market movements, indices, trading sessions, and investor sentiment.",
        "commodities": "Oil, gold, metals, agricultural commodities, and futures markets.",
        "currencies": "Foreign exchange, currency values, exchange rates, and central bank moves.",
        "market_analysis": "Market commentary, technical analysis, forecasts, and economic indicators.",
    },
    "startups": {
        "founders": "Startup founders, founding teams, founder stories, and leadership.",
        "venture_capital": "Venture funding, investors, pitching, valuations, and funding rounds.",
        "early_stage": "Early-stage startup building, product-market fit, and minimum viable products.",
        "startup_growth": "Scaling startups, hiring, revenue growth, and expansion challenges.",
    },
    "economy": {
        "inflation": "Inflation rates, rising prices, purchasing power, and cost of living.",
        "interest_rates": "Central bank rates, borrowing costs, monetary policy, and rate decisions.",
        "employment": "Labour markets, unemployment, job creation, and workforce participation.",
        "economic_policy": "Fiscal policy, government spending, taxation, and economic stimulus.",
    },
    "real_estate": {
        "housing": "Housing markets, home prices, affordability, and housing supply.",
        "property_market": "Property sales, commercial real estate, valuations, and market trends.",
        "renting": "Tenancy, rents, landlord-tenant issues, and rental agreements.",
        "home_buying": "Mortgages, home inspections, closing, and first-time buyer guidance.",
    },
    "jobs": {
        "job_openings": "Job vacancies, recruitment ads, openings, and hiring announcements.",
        "hiring": "Hiring processes, interviews, onboarding, and employer practices.",
        "recruitment": "Recruiters, talent search, headhunting, and candidate sourcing.",
        "opportunities": "Career opportunities, internships, apprenticeships, and work placements.",
    },
    "career": {
        "career_growth": "Career progression, promotions, raises, and long-term career paths.",
        "professional_skills": "Workplace skills, communication, leadership, and productivity.",
        "advancement": "Moving into senior roles, management, and professional advancement.",
        "resumes_interviews": "Resumes, CVs, cover letters, interviews, and job applications.",
    },
    "technology": {
        "tech_products": "Consumer technology products, devices, platforms, and launches.",
        "innovation": "Technical innovation, emerging technologies, patents, and research advances.",
        "digital_services": "Online services, cloud platforms, apps, and digital infrastructure.",
        "computing_trends": "Computing trends, hardware developments, and future technology ideas.",
    },
    "gadgets": {
        "smartphones": "Smartphones, mobile devices, phone reviews, and phone operating systems.",
        "laptops": "Laptops, notebooks, tablets, and portable computing devices.",
        "wearables": "Smartwatches, fitness trackers, headphones, and wearable devices.",
        "device_reviews": "Reviews, comparisons, benchmarks, and buying advice for gadgets.",
    },
    "ai": {
        "machine_learning": "Machine learning models, training data, algorithms, and prediction systems.",
        "generative_ai": "Generative models, chatbots, image generation, and AI-created content.",
        "ai_research": "AI research papers, benchmarks, model capabilities, and safety studies.",
        "ai_applications": "Practical AI applications in business, healthcare, education, and daily life.",
    },
    "software": {
        "programming": "Programming languages, coding practices, debugging, and developer workflows.",
        "app_development": "Mobile apps, web apps, software products, and user experience design.",
        "frameworks": "Frameworks, libraries, SDKs, APIs, and development tooling.",
        "devops": "Deployment, CI/CD, servers, containers, monitoring, and software operations.",
    },
    "cybersecurity": {
        "privacy": "Data privacy, personal information protection, tracking, and consent.",
        "malware": "Viruses, ransomware, phishing, exploits, and malicious software.",
        "network_security": "Firewalls, secure networks, encryption, and infrastructure defence.",
        "security_practices": "Password hygiene, multi-factor authentication, updates, and best practices.",
    },
    "science": {
        "discovery": "Scientific discoveries, breakthroughs, and new findings.",
        "research_methods": "Scientific methods, experiments, peer review, and reproducibility.",
        "experiments": "Laboratory studies, trials, measurements, and experimental results.",
        "science_news": "Reports about scientific progress, institutions, and research funding.",
    },
    "space": {
        "missions": "Space missions, spacecraft, crewed flights, and planetary exploration.",
        "astronomy": "Stars, planets, galaxies, telescopes, and astronomical observations.",
        "satellites": "Satellites, orbits, launch services, and satellite-based services.",
        "exploration": "Space exploration programmes, space agencies, and future colonisation ideas.",
    },
    "environment": {
        "conservation": "Wildlife conservation, habitat protection, parks, and biodiversity.",
        "pollution": "Air pollution, water pollution, waste, plastics, and contamination.",
        "ecosystems": "Forests, oceans, rivers, soil, and ecological systems.",
        "environmental_policy": "Environmental laws, sustainability policy, and conservation funding.",
    },
    "climate": {
        "climate_change": "Global warming, greenhouse gases, emissions, and climate impacts.",
        "climate_policy": "Climate agreements, carbon pricing, emissions targets, and climate laws.",
        "climate_science": "Climate models, temperature records, ice sheets, and climate research.",
        "extreme_weather": "Heatwaves, droughts, floods, storms, and climate-linked disasters.",
    },
    "health": {
        "healthcare": "Healthcare systems, hospitals, clinics, doctors, and patient care.",
        "public_health": "Disease prevention, vaccination, health campaigns, and population health.",
        "hospitals": "Hospital operations, emergency care, surgery, and inpatient services.",
        "wellbeing": "General wellbeing, healthy habits, preventive care, and quality of life.",
    },
    "medicine": {
        "diagnosis": "Symptoms, diagnosis, testing, medical imaging, and clinical assessment.",
        "treatment": "Medical treatments, therapies, procedures, and recovery plans.",
        "medication": "Prescription drugs, dosage, side effects, interactions, and pharmacies.",
        "clinical_care": "Clinical practice, patient management, nursing, and specialist care.",
    },
    "nutrition": {
        "diet": "Diet plans, eating patterns, calories, and nutritional balance.",
        "nutritional_value": "Vitamins, minerals, protein, fibre, and food nutrient content.",
        "eating_habits": "Meal timing, snacking, emotional eating, and long-term food habits.",
        "food_health": "Links between food choices, health outcomes, and disease prevention.",
    },
    "fitness": {
        "exercise": "Exercise routines, physical activity, and workout plans.",
        "workouts": "Gym workouts, home workouts, circuit training, and training schedules.",
        "strength_training": "Weightlifting, resistance training, muscle gain, and strength goals.",
        "endurance": "Running, cycling, swimming, cardio training, and stamina building.",
    },
    "wellness": {
        "mindfulness": "Mindfulness practices, present-moment awareness, and relaxation.",
        "stress_management": "Stress reduction, coping strategies, burnout prevention, and rest.",
        "healthy_routines": "Sleep, daily habits, self-care, and balanced routines.",
        "lifestyle_balance": "Work-life balance, leisure, relationships, and overall life satisfaction.",
    },
    "mental_health": {
        "therapy": "Counselling, psychotherapy, CBT, and professional mental health support.",
        "psychology": "Human behaviour, cognition, emotions, and psychological research.",
        "emotional_health": "Emotional regulation, self-esteem, resilience, and coping with distress.",
        "mental_illness": "Depression, anxiety, bipolar disorder, PTSD, and mental health conditions.",
    },
    "parenting": {
        "childcare": "Childcare arrangements, babysitting, daycare, and early years care.",
        "family_life": "Family routines, sibling relationships, and home life with children.",
        "raising_children": "Child development, discipline, education, and upbringing advice.",
        "parenting_advice": "Parenting guides, parent support, and advice for different age stages.",
    },
    "relationships": {
        "dating": "Romantic dating, relationships, matchmaking, and dating advice.",
        "friendships": "Friendship, social bonds, peer relationships, and maintaining connections.",
        "family_relationships": "Family dynamics, intergenerational relationships, and kinship.",
        "communication": "Communication skills, conflict resolution, boundaries, and emotional expression.",
    },
    "lifestyle": {
        "daily_routines": "Daily habits, schedules, morning and evening routines, and productivity.",
        "personal_interests": "Hobbies, tastes, personal style, and individual interests.",
        "living_tips": "Practical life tips, homeorganisation, budgeting, and time management.",
        "modern_life": "Modern societal life, urban living, digital life, and contemporary culture.",
    },
    "education": {
        "schools": "Primary and secondary schools, classrooms, teachers, and school systems.",
        "teaching": "Teaching methods, lesson planning, educators, and classroom practice.",
        "learning_systems": "Curricula, assessments, grading, and formal education structures.",
        "education_policy": "School policy, education reform, funding, and access to education.",
    },
    "academic": {
        "research_papers": "Academic papers, journals, citations, and scholarly publishing.",
        "universities": "University life, admissions, professors, degrees, and campus news.",
        "scholarship": "Scholarly research, grants, academic recognition, and intellectual work.",
        "academic_careers": "Academic jobs, tenure, research positions, and scholarly career paths.",
    },
    "learning": {
        "study_methods": "Active recall, spaced repetition, note-taking, and effective study methods.",
        "skill_learning": "Learning new skills, practice routines, and skill development.",
        "online_courses": "MOOCs, online classes, tutorials, and remote learning platforms.",
        "self_education": "Self-directed learning, autodidact methods, and independent study.",
    },
    "books": {
        "literature": "Literary works, novels, poetry, classics, and storytelling.",
        "authors": "Writers, authors, biographies, book signings, and author interviews.",
        "reading": "Reading habits, book recommendations, libraries, and reading culture.",
        "publishing": "Publishing houses, editing, book launches, and the book industry.",
    },
    "languages": {
        "language_learning": "Learning foreign languages, vocabulary, grammar, and fluency practice.",
        "linguistics": "Language structure, phonetics, syntax, semantics, and linguistic theory.",
        "translation": "Translation, interpretation, localisation, and cross-language communication.",
        "multilingual_culture": "Multilingual communities, language preservation, and cultural identity.",
    },
    "study": {
        "exam_preparation": "Revision for exams, practice tests, study plans, and exam techniques.",
        "revision": "Reviewing notes, summarising material, and consolidating knowledge.",
        "study_habits": "Study schedules, focus, concentration, and academic routines.",
        "note_taking": "Lecture notes, annotation, summaries, and organised study materials.",
    },
    "entertainment": {
        "general_entertainment": "General entertainment news, shows, celebrities, and leisure.",
        "leisure": "Leisure activities, hobbies, games, and recreational culture.",
        "cultural_events": "Festivals, premieres, award shows, and entertainment events.",
        "entertainment_industry": "Studios, production companies, streaming platforms, and entertainment business.",
    },
    "movies": {
        "films": "Feature films, movie releases, cinema news, and film criticism.",
        "cinema": "Cinemas, screenings, film festivals, and the movie-going experience.",
        "actors": "Actors, performances, casting, and actor careers.",
        "directors": "Film directors, screenwriting, production, and cinematography.",
    },
    "tv": {
        "television_series": "TV series, episodes, seasons, and television storytelling.",
        "streaming": "Streaming platforms, streaming releases, and on-demand viewing.",
        "broadcast": "Broadcast television, live TV, channels, and scheduled programming.",
        "binge_watching": "Binge-watching habits, serialized viewing, and TV recommender culture.",
    },
    "music": {
        "songs": "Songs, singles, lyrics, composition, and music releases.",
        "musicians": "Musicians, bands, singers, producers, and artist careers.",
        "albums": "Albums, EPs, tracklists, reviews, and album launches.",
        "concerts": "Concerts, tours, festivals, live performances, and ticket sales.",
    },
    "art": {
        "visual_art": "Painting, sculpture, drawing, photography as art, and visual creativity.",
        "artists": "Artists, studios, artist biographies, and creative practice.",
        "galleries": "Art galleries, museums, exhibitions, and collections.",
        "creative_work": "Creative processes, commissions, installation art, and artistic techniques.",
    },
    "theater": {
        "stage_plays": "Stage plays, scripts, productions, and theatrical performances.",
        "performances": "Live performances, acting, direction, and stagecraft.",
        "theatre_actors": "Theatre actors, casting, rehearsals, and stage careers.",
        "productions": "Theatre productions, venues, set design, and company operations.",
    },
    "celebrity": {
        "celebrities": "Famous people, public figures, celebrity news, and media attention.",
        "public_figures": "Public appearances, interviews, statements, and celebrity conduct.",
        "entertainment_news": "Celebrity gossip, relationship news, and entertainment headlines.",
        "red_carpet": "Awards ceremonies, red carpet events, fashion, and public appearances.",
    },
    "pop_culture": {
        "memes": "Internet memes, viral jokes, trends, and shareable culture.",
        "fandom": "Fan communities, conventions, fan art, and fandom behaviour.",
        "cultural_trends": "Popular trends, slang, fashion moments, and cultural phenomena.",
        "internet_culture": "Online culture, social media trends, creator culture, and digital communities.",
    },
    "sports": {
        "sports_events": "Sports competitions, matches, tournaments, and championship events.",
        "athletes": "Athletes, sports stars, training, and athlete careers.",
        "competitions": "Leagues, cups, playoffs, rankings, and competitive structures.",
        "sports_news": "Sports news, transfers, management, injuries, and team updates.",
    },
    "football": {
        "football_matches": "Football match reports, results, scores, and fixtures.",
        "football_clubs": "Football clubs, squads, transfers, finances, and club management.",
        "football_players": "Football players, skills, careers, contracts, and player news.",
        "football_leagues": "Football leagues, standings, promotion, relegation, and competitions.",
    },
    "basketball": {
        "basketball_games": "Basketball games, scores, highlights, and playoff series.",
        "basketball_teams": "Basketball teams, rosters, trades, coaching, and franchise news.",
        "basketball_players": "Basketball players, stats, careers, contracts, and performances.",
        "basketball_leagues": "Basketball leagues, standings, drafts, and championship competitions.",
    },
    "soccer": {
        "soccer_matches": "Soccer match results, fixtures, goals, and tactical analysis.",
        "soccer_clubs": "Soccer clubs, academies, transfers, and club ownership.",
        "soccer_players": "Soccer players, skills, contracts, and player development.",
        "soccer_leagues": "Soccer leagues, cups, standings, and international tournaments.",
    },
    "tennis": {
        "tennis_matches": "Tennis matches, scores, sets, and tournament results.",
        "tennis_players": "Tennis players, rankings, careers, contracts, and coaching.",
        "tournaments": "Grand Slams, ATP and WTA events, and tennis tournament schedules.",
        "rankings": "Tennis rankings, seeds, points systems, and qualification.",
    },
    "motorsports": {
        "racing": "Motor racing, Formula racing, rallies, and endurance racing.",
        "drivers": "Racing drivers, teams, helmet brands, and driver careers.",
        "motorsport_teams": "Racing teams, engineers, sponsors, and technical development.",
        "motorsport_events": "Grand Prix events, qualifying, pit stops, and race day coverage.",
    },
    "esports": {
        "competitive_gaming": "Competitive video gaming, rankings, strategies, and pro scenes.",
        "esports_tournaments": "Esports tournaments, brackets, prize pools, and championships.",
        "esports_teams": "Esports organisations, rosters, coaches, and management.",
        "pro_players": "Professional gamers, streams, contracts, and player careers.",
    },
    "gaming": {
        "video_games": "Video game releases, reviews, genres, and game design.",
        "consoles": "Game consoles, handhelds, controllers, and hardware revisions.",
        "game_releases": "Launch dates, trailers, updates, DLC, and patches.",
        "gaming_culture": "Gaming communities, streamers, conventions, and gaming culture.",
    },
    "travel": {
        "tourism": "Tourism, sightseeing, travel guides, and popular destinations.",
        "trips": "Holidays, weekend trips, road trips, and travel itineraries.",
        "destinations": "Cities, countries, landmarks, beaches, and travel locations.",
        "transport": "Flights, trains, buses, ferries, and local transport for travellers.",
    },
    "food": {
        "food_culture": "Food traditions, cuisines, food history, and culinary culture.",
        "restaurants": "Restaurants, cafes, chefs, menu reviews, and dining experiences.",
        "dining": "Dining out, table etiquette, food service, and restaurant trends.",
        "cuisines": "Regional cuisines, national dishes, flavours, and ingredient traditions.",
    },
    "cooking": {
        "recipes": "Recipes, ingredient lists, cooking steps, and meal ideas.",
        "cooking_techniques": "Chopping, frying, roasting, baking, and other cooking methods.",
        "kitchen_tools": "Knives, pans, appliances, cookware, and kitchen gadgets.",
        "meal_preparation": "Meal prep, batch cooking, food storage, and planning meals ahead.",
    },
    "drinks": {
        "beverages": "Drinks, soft drinks, juices, smoothies, and refreshments.",
        "coffee": "Coffee beans, brewing methods, espresso, cafes, and coffee culture.",
        "tea": "Tea varieties, brewing, tea ceremonies, and tea culture.",
        "cocktails": "Cocktails, mixology, spirits, bar culture, and non-alcoholic drinks.",
    },
    "fashion": {
        "clothing": "Clothing, garments, fabrics, and wardrobe essentials.",
        "style": "Personal style, outfits, styling advice, and fashion aesthetics.",
        "designers": "Fashion designers, labels, collections, and fashion houses.",
        "fashion_trends": "Seasonal trends, runway looks, street style, and fashion weeks.",
    },
    "beauty": {
        "skincare": "Skincare routines, cleansers, moisturisers, sunscreens, and skin health.",
        "makeup": "Makeup products, techniques, tutorials, and beauty looks.",
        "grooming": "Personal grooming, hair care, shaving, and hygiene routines.",
        "cosmetics": "Cosmetic products, brands, ingredients, and beauty reviews.",
    },
    "home_garden": {
        "home_improvement": "Renovations, repairs, decorating, and home upgrades.",
        "gardening": "Gardening, planting, soil, flowers, vegetables, and lawn care.",
        "interiors": "Interior design, furniture, colour schemes, and room layouts.",
        "household_projects": "Household maintenance, organisation, cleaning, and weekend projects.",
    },
    "diy": {
        "crafts": "Craft projects, homemade gifts, knitting, woodwork, and creative making.",
        "repairs": "Fixing broken items, home repairs, troubleshooting, and maintenance.",
        "tutorials": "Step-by-step DIY guides, instructions, and project walkthroughs.",
        "home_projects": "Do-it-yourself home projects, upcycling, and custom builds.",
    },
    "automotive": {
        "cars": "Cars, models, reviews, buying advice, and automotive technology.",
        "vehicle_maintenance": "Servicing, repairs, tyres, fluids, and vehicle upkeep.",
        "driving": "Driving conditions, road safety, licences, and driving culture.",
        "automotive_culture": "Car communities, classic cars, motorsports fandom, and car shows.",
    },
    "pets": {
        "pet_care": "Pet care routines, feeding, grooming, exercise, and companionship.",
        "dogs": "Dogs, breeds, training, behaviour, and dog health.",
        "cats": "Cats, breeds, behaviour, litter, and feline health.",
        "pet_health": "Veterinary care, vaccinations, illnesses, and pet wellbeing.",
    },
    "animals": {
        "wildlife": "Wild animals, habitats, migration, and wildlife conservation.",
        "animal_welfare": "Animal rights, welfare standards, rescue, and ethical treatment.",
        "zoology": "Animal biology, behaviour, classification, and zoological research.",
        "habitats": "Forests, oceans, wetlands, deserts, and other animal habitats.",
    },
    "hobbies": {
        "crafts": "Creative hobbies, making, sewing, modelling, and artistic pastimes.",
        "collecting": "Collecting cards, coins, stamps, memorabilia, and collectibles.",
        "leisure_activities": "Leisure pastimes, puzzles, board games, and recreational interests.",
        "hobby_projects": "Personal projects, hobby setups, and hands-on creative work.",
    },
    "photography": {
        "cameras": "Cameras, lenses, sensors, accessories, and photography gear.",
        "photo_techniques": "Exposure, composition, lighting, depth of field, and shooting styles.",
        "photo_culture": "Photography communities, street photography, portraits, and photo essays.",
        "photo_editing": "Editing software, RAW processing, retouching, and colour grading.",
    },
    "religion": {
        "faith": "Religious faith, belief systems, spirituality, and personal conviction.",
        "religious_practices": "Prayer, worship, rituals, holidays, and religious observance.",
        "religious_communities": "Churches, mosques, temples, synagogues, and faith communities.",
        "beliefs": "Theology, doctrine, religious texts, and moral teaching.",
    },
    "spirituality": {
        "mindfulness": "Mindfulness meditation, awareness practices, and contemplative life.",
        "meditation": "Meditation techniques, retreats, breathing exercises, and inner calm.",
        "personal_meaning": "Purpose, meaning, values, reflection, and existential questions.",
        "spiritual_practices": "Yoga, energy practices, ritual, and non-religious spiritual paths.",
    },
    "social": {
        "social_trends": "Changes in society, demographics, behaviour, and cultural norms.",
        "social_life": "Parties, gatherings, nightlife, and everyday social interaction.",
        "society": "Social structures, institutions, inequality, and community life.",
        "social_interaction": "Communication, networking, group dynamics, and social behaviour.",
    },
    "community": {
        "neighbourhoods": "Neighbourhood life, local identity, and community spaces.",
        "volunteering": "Volunteer work, charity drives, mutual aid, and community service.",
        "civic_life": "Civic participation, town halls, public meetings, and local democracy.",
        "local_groups": "Clubs, associations, faith groups, and community organisations.",
    },
    "activism": {
        "social_movements": "Social movements, campaigns, collective action, and change efforts.",
        "protests": "Demonstrations, marches, strikes, sit-ins, and public protest.",
        "advocacy": "Policy advocacy, lobbying, awareness campaigns, and rights campaigns.",
        "organising": "Community organising, coalition building, and grassroots mobilisation.",
    },
    "history": {
        "historical_events": "Past events, wars, revolutions, treaties, and historical timelines.",
        "historical_figures": "Historical leaders, explorers, writers, and influential people.",
        "archaeology": "Archaeological finds, digs, artefacts, and ancient civilisations.",
        "historical_analysis": "Historical interpretation, historiography, causes, and consequences.",
    },
}

NULL_KIB_TAXONOMY: dict[str, dict[str, str]] = {
    category: dict(topics) for category, topics in _TOPIC_DESCRIPTIONS.items()
}

_EXPECTED_CATEGORIES = {category.value for category in Categories}
_ACTUAL_CATEGORIES = set(NULL_KIB_TAXONOMY)

if _ACTUAL_CATEGORIES != _EXPECTED_CATEGORIES:
    missing = sorted(_EXPECTED_CATEGORIES - _ACTUAL_CATEGORIES)
    extra = sorted(_ACTUAL_CATEGORIES - _EXPECTED_CATEGORIES)
    raise RuntimeError(
        "NULL KIB annotator taxonomy does not match Categories: "
        f"missing={missing}, extra={extra}"
    )

for _category, _topics in NULL_KIB_TAXONOMY.items():
    if len(_topics) < MIN_TOPICS_PER_CATEGORY:
        raise RuntimeError(
            f"Taxonomy category {_category!r} has {len(_topics)} topics; "
            f"minimum is {MIN_TOPICS_PER_CATEGORY}"
        )
    for _topic, _description in _topics.items():
        if not _topic.strip() or not _description.strip():
            raise RuntimeError(
                f"Taxonomy category {_category!r} has an empty topic or description"
            )
