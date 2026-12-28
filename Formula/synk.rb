class Synk < Formula
  desc "Command-line client for the Synkronus data synchronization server"
  homepage "https://opendataensemble.org/"
  license "MIT"

  on_macos do
    on_arm do
      url "https://github.com/OpenDataEnsemble/ode/releases/download/v1.4.0/synkronus-cli-darwin-arm64"
      sha256 "c35a1b431dc32db954f502c78d4f33aa40649c5211810b432d346ef94da5bb60"
    end
    on_intel do
      url "https://github.com/OpenDataEnsemble/ode/releases/download/v1.4.0/synkronus-cli-darwin-amd64"
      sha256 "8e60ec255abbb624a66aec7b05a8dd162a1090da6729fa3a5eaf343ba6de9b5f"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/OpenDataEnsemble/ode/releases/download/v1.4.0/synkronus-cli-linux-arm64"
      sha256 "7365aff40a7658181486946aa74878494bc102f11a65e7b424af8ad85b127927"
    end
    on_intel do
      url "https://github.com/OpenDataEnsemble/ode/releases/download/v1.4.0/synkronus-cli-linux-amd64"
      sha256 "5b1bbbd1411b1d812b4873db3fedabee1d7a53efb5054cf3fe0f9dfbda2f9e87"
    end
  end

  def install
    bin.install Dir["synkronus-cli-*"].first => "synk"
    # Release binaries download without execute permission.
    chmod 0755, bin/"synk"
    generate_completions_from_executable(bin/"synk", "completion")
  end

  test do
    assert_match "v#{version}", shell_output("#{bin}/synk version")
  end
end
