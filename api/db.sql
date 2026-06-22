-- Entidades Fuertes
CREATE TABLE "User" (
    id_user UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL
);

CREATE TABLE Song (
    id_song UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(255) NOT NULL,
    song_year INTEGER,
    duration INTEGER NOT NULL,
    file_route VARCHAR(500) NOT NULL,
    cover_route VARCHAR(500),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE Playlist (
    id_playlist UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    song_count INTEGER DEFAULT 0,
    description TEXT,
    cover_route VARCHAR(500),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    is_favorite BOOLEAN DEFAULT FALSE
);

CREATE TABLE Author (
    id_author UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    description TEXT
);

CREATE TABLE Album (
    id_album UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    cover_route VARCHAR(500),
    description TEXT,
    release_date DATE
);

CREATE TABLE Genre (
    id_genre UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100) NOT NULL,
    description TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE Origin (
    id_origin UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title VARCHAR(255) NOT NULL
);

-- Tablas Pivote (N:M)
CREATE TABLE Playlist_Song (
    id_playlist UUID REFERENCES Playlist(id_playlist) ON DELETE CASCADE,
    id_song UUID REFERENCES Song(id_song) ON DELETE CASCADE,
    sort_order INTEGER NOT NULL,
    PRIMARY KEY (id_playlist, id_song)
);

CREATE TABLE Album_Author (
    id_album UUID REFERENCES Album(id_album) ON DELETE CASCADE,
    id_author UUID REFERENCES Author(id_author) ON DELETE CASCADE,
    PRIMARY KEY (id_album, id_author)
);

CREATE TABLE Album_Song (
    id_album UUID REFERENCES Album(id_album) ON DELETE CASCADE,
    id_song UUID REFERENCES Song(id_song) ON DELETE CASCADE,
    track_number INTEGER NOT NULL,
    PRIMARY KEY (id_album, id_song)
);

CREATE TABLE Song_Author (
    id_song UUID REFERENCES Song(id_song) ON DELETE CASCADE,
    id_author UUID REFERENCES Author(id_author) ON DELETE CASCADE,
    PRIMARY KEY (id_song, id_author)
);

CREATE TABLE Genre_Song (
    id_genre UUID REFERENCES Genre(id_genre) ON DELETE CASCADE,
    id_song UUID REFERENCES Song(id_song) ON DELETE CASCADE,
    PRIMARY KEY (id_genre, id_song)
);

CREATE TABLE Song_Origin (
    id_origin UUID REFERENCES Origin(id_origin) ON DELETE CASCADE,
    id_song UUID REFERENCES Song(id_song) ON DELETE CASCADE,
    added_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    PRIMARY KEY (id_origin, id_song)
);

-- Relaciones 1:N
CREATE TABLE Song_History (
    id_history UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    id_song UUID REFERENCES Song(id_song) ON DELETE CASCADE,
    listened_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE Playbacks (
    id_playback UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    id_song UUID REFERENCES Song(id_song) ON DELETE CASCADE,
    played_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);


-- Obtenemos todos los datos de una cancion cuando va a ser reproducida.
CREATE OR REPLACE FUNCTION get_song_details(p_id_song UUID[])
RETURNS TABLE (
    id_song UUID,
    title VARCHAR,
    song_year INTEGER,
    duration INTEGER,
    file_route VARCHAR,
    cover_route VARCHAR,
    playbacks_count BIGINT,
    authors TEXT,
    albums TEXT,
    genres TEXT
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        s.id_song,
        s.title,
        s.song_year,
        s.duration,
        s.file_route,
        s.cover_route,
        (SELECT COUNT(*)::BIGINT FROM Playbacks p WHERE p.id_song = s.id_song) AS playbacks_count,
        (
            SELECT STRING_AGG(a.name, ', ') 
            FROM Song_Author sa 
            JOIN Author a ON sa.id_author = a.id_author 
            WHERE sa.id_song = s.id_song
        ) AS authors,
        (
            SELECT STRING_AGG(al.name, ', ') 
            FROM Album_Song als 
            JOIN Album al ON als.id_album = al.id_album 
            WHERE als.id_song = s.id_song
        ) AS albums,
        (
            SELECT STRING_AGG(g.name, ', ') 
            FROM Genre_Song gs 
            JOIN Genre g ON gs.id_genre = g.id_genre 
            WHERE gs.id_song = s.id_song
        ) AS genres
    FROM Song s
    WHERE s.id_song = ANY(p_id_song);
END;
$$ LANGUAGE plpgsql;


-- Obtenemos todos los ids para hacer un SELECT * FROM WHERE id = ANY($param); en el controller
CREATE OR REPLACE FUNCTION global_search(p_search_term VARCHAR)
RETURNS TABLE (
    entity_type VARCHAR,
    entity_id UUID
) AS $$
BEGIN
    RETURN QUERY
    SELECT 'Song'::VARCHAR, id_song FROM Song WHERE title ILIKE '%' || p_search_term || '%'
    UNION ALL
    SELECT 'Author'::VARCHAR, id_author FROM Author WHERE name ILIKE '%' || p_search_term || '%'
    UNION ALL
    SELECT 'Playlist'::VARCHAR, id_playlist FROM Playlist WHERE name ILIKE '%' || p_search_term || '%'
    UNION ALL
    SELECT 'Genre'::VARCHAR, id_genre FROM Genre WHERE name ILIKE '%' || p_search_term || '%';
END;
$$ LANGUAGE plpgsql;


-- Añade un registro al historial
CREATE OR REPLACE FUNCTION add_song_history(p_id_song UUID)
RETURNS VOID AS $$
BEGIN
    INSERT INTO Song_History (id_song) VALUES (p_id_song);
END;
$$ LANGUAGE plpgsql;


-- Añade una cancion obteniendo la metadata
CREATE OR REPLACE FUNCTION insert_song_metadata(
    p_file VARCHAR,
    p_title VARCHAR,
    p_duration INTEGER,
    p_author VARCHAR,
    p_album VARCHAR,
    p_year INTEGER,
    p_genre VARCHAR,
    p_cover VARCHAR
) RETURNS UUID AS $$
DECLARE
    v_song_id UUID;
    v_author_id UUID;
    v_album_id UUID;
    v_genre_id UUID;
BEGIN
    -- 1. Insertar la canción
    INSERT INTO Song (title, song_year, duration, file_route, cover_route)
    VALUES (p_title, p_year, p_duration, p_file, p_cover)
    RETURNING id_song INTO v_song_id;

    -- 2. Autor (Get or Create)
    IF p_author IS NOT NULL AND p_author != '' THEN
        SELECT id_author INTO v_author_id FROM Author WHERE name = p_author;
        IF v_author_id IS NULL THEN
            INSERT INTO Author (name) VALUES (p_author) RETURNING id_author INTO v_author_id;
        END IF;
        INSERT INTO Song_Author (id_song, id_author) VALUES (v_song_id, v_author_id);
    END IF;

    -- 3. Álbum (Get or Create)
    IF p_album IS NOT NULL AND p_album != '' THEN
        SELECT id_album INTO v_album_id FROM Album WHERE name = p_album;
        IF v_album_id IS NULL THEN
            INSERT INTO Album (name, cover_route) VALUES (p_album, p_cover) RETURNING id_album INTO v_album_id;
        END IF;
        -- Nota: track_number es NOT NULL en tu schema. Se asigna 1 por defecto.
        INSERT INTO Album_Song (id_album, id_song, track_number) VALUES (v_album_id, v_song_id, 1);
    END IF;

    -- 4. Género (Get or Create)
    IF p_genre IS NOT NULL AND p_genre != '' THEN
        SELECT id_genre INTO v_genre_id FROM Genre WHERE name = p_genre;
        IF v_genre_id IS NULL THEN
            INSERT INTO Genre (name) VALUES (p_genre) RETURNING id_genre INTO v_genre_id;
        END IF;
        INSERT INTO Genre_Song (id_genre, id_song) VALUES (v_genre_id, v_song_id);
    END IF;

    RETURN v_song_id;
END;
$$ LANGUAGE plpgsql;


-- Reordenar una playlist
CREATE OR REPLACE FUNCTION reorder_playlist_song(p_playlist UUID, p_song UUID, p_new_order INTEGER)
RETURNS VOID AS $$
DECLARE
    v_old_order INTEGER;
BEGIN
    SELECT sort_order INTO v_old_order FROM Playlist_Song 
    WHERE id_playlist = p_playlist AND id_song = p_song;
    
    IF v_old_order IS NULL OR v_old_order = p_new_order THEN
        RETURN;
    END IF;

    -- Mueve temporalmente la canción actual a un orden negativo para evitar colisiones de constraints (si tuvieras UNIQUE)
    UPDATE Playlist_Song SET sort_order = -1 
    WHERE id_playlist = p_playlist AND id_song = p_song;

    IF p_new_order > v_old_order THEN
        UPDATE Playlist_Song SET sort_order = sort_order - 1
        WHERE id_playlist = p_playlist AND sort_order > v_old_order AND sort_order <= p_new_order;
    ELSE
        UPDATE Playlist_Song SET sort_order = sort_order + 1
        WHERE id_playlist = p_playlist AND sort_order >= p_new_order AND sort_order < v_old_order;
    END IF;

    -- Asigna el nuevo orden
    UPDATE Playlist_Song SET sort_order = p_new_order
    WHERE id_playlist = p_playlist AND id_song = p_song;
END;
$$ LANGUAGE plpgsql;


-- Obtenemos la playlist completa por un id

CREATE OR REPLACE FUNCTION get_playlist_songs(p_id_playlist UUID)
RETURNS TABLE (
    id_song UUID,
    sort_order INTEGER,
    title VARCHAR,
    song_year INTEGER,
    duration INTEGER,
    file_route VARCHAR,
    cover_route VARCHAR,
    playbacks_count BIGINT,
    authors TEXT,
    albums TEXT,
    genres TEXT
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        ps.id_song,
        ps.sort_order,
        ssi.title,
        ssi.song_year,
        ssi.duration,
        ssi.file_route,
        ssi.cover_route,
        ssi.playbacks_count,
        ssi.authors,
        ssi.albums,
        ssi.genres
    FROM Playlist_Song ps
    -- Usamos LATERAL para traernos toda la info enriquecida de cada canción
    CROSS JOIN LATERAL get_song_details(ARRAY[ps.id_song]) ssi
    WHERE ps.id_playlist = p_id_playlist
    ORDER BY ps.sort_order ASC;
END;
$$ LANGUAGE plpgsql;
